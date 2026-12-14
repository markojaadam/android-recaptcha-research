"""Index immutable, private historical material without extracting archives."""

from __future__ import annotations

import collections
import datetime as dt
import hashlib
import json
import pathlib
import re
import stat
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
SOURCE = ROOT / "src-orig"
OUTPUT = pathlib.Path(__file__).resolve().parents[1] / "private" / "evidence"
MAX_MEMBER = 32 * 1024 * 1024
MAX_ARCHIVE = 256 * 1024 * 1024
ATTACHMENT = re.compile(r"\[Attachment: ([^\]]+)\]")
TOPICS = (
    "protobuf", "type1", "type2", "type3", "signal", "vm", "opcode",
    "trace", "host", "replay", "crypto", "mri", "mrr", "mlg", "flow",
    "frida", "reader", "bootstrap", "profile", "roundtrip", "capture",
)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def stage(path: str) -> str:
    p = path.lower()
    for token in ("consistent_flow_project_type1", "consistent_flow_project_full",
                  "consistent_flow_project", "mrr_generator", "mlg_generator",
                  "vm_type3_dynamic", "vm_offline_project_roundtrip",
                  "vm_offline_project_hybrid", "vm_offline_project_replay",
                  "vm_offline_project_hostcalls", "vm_offline_project_finished_decoder",
                  "vm_offline_project_2", "vm_offline_project", "type3_capture"):
        if token in p:
            return token
    return "loose_or_initial"


def sensitivity(path: str) -> str:
    p = path.lower()
    if any(x in p for x in ("device_profile", "host_profile", "mri_req", "mri_res",
                              "mrr_req", "mlg_req", "capture", "payload", ".log",
                              "conversation", "type1_")):
        return "private_capture_or_identity"
    if p.endswith((".java", ".smali", ".js.orig")):
        return "private_third_party_or_instrumentation"
    if p.endswith((".bin", ".zip")):
        return "private_binary"
    return "review_before_publication"


def inventory() -> list[dict]:
    rows = []
    for path in sorted(SOURCE.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT).as_posix()
        raw = path.read_bytes()
        row = dict(id=f"F{len(rows)+1:05d}", path=rel, size=len(raw),
                   sha256=sha256(raw), mtime_utc=dt.datetime.fromtimestamp(
                       path.stat().st_mtime, dt.timezone.utc).isoformat(),
                   stage=stage(rel), sensitivity=sensitivity(rel),
                   inspectable=True, kind="file", derived_from=[])
        rows.append(row)
        if path.suffix.lower() != ".zip":
            continue
        try:
            with zipfile.ZipFile(path) as archive:
                entries = archive.infolist()
                if sum(i.file_size for i in entries) > MAX_ARCHIVE:
                    raise ValueError("archive exceeds uncompressed size bound")
                for item in entries:
                    member = pathlib.PurePosixPath(item.filename)
                    safe = (not member.is_absolute() and ".." not in member.parts
                            and item.file_size <= MAX_MEMBER
                            and not stat.S_ISLNK(item.external_attr >> 16))
                    if item.is_dir():
                        continue
                    member_path = f"{rel}!/{item.filename}"
                    data = archive.read(item) if safe else None
                    rows.append(dict(id=f"F{len(rows)+1:05d}", path=member_path,
                        size=item.file_size, sha256=sha256(data) if data is not None else None,
                        mtime_utc=None, stage=stage(member_path),
                        sensitivity=sensitivity(member_path), inspectable=safe,
                        kind="zip_member", derived_from=[row["id"]],
                        issue=None if safe else "unsafe_or_oversized_member"))
        except (ValueError, zipfile.BadZipFile, RuntimeError) as exc:
            row["issue"] = f"archive_unreadable: {type(exc).__name__}"
    by_hash = collections.defaultdict(list)
    for row in rows:
        if row.get("sha256"):
            by_hash[row["sha256"]].append(row["id"])
    for row in rows:
        group = by_hash.get(row.get("sha256"), [])
        row["identical_to"] = group[0] if group and group[0] != row["id"] else None
    return rows


def conversation(rows: list[dict]) -> tuple[list[dict], list[dict]]:
    conversation_files = [path for path in SOURCE.iterdir()
                          if path.name.casefold() == "conversation.json"]
    if len(conversation_files) != 1:
        raise FileNotFoundError("expected one conversation.json in the input directory")
    source = json.loads(conversation_files[0].read_text())
    messages = source["messages"]
    index = []
    attachments = []
    by_name = collections.defaultdict(list)
    by_family = collections.defaultdict(list)
    def family(name: str) -> str:
        return re.sub(r"\s*\(\d+\)(?=\.)", "", name.casefold()).removesuffix(".bak")
    for row in rows:
        basename = pathlib.PurePosixPath(row["path"].split("!/")[-1]).name
        by_name[basename.casefold()].append(row)
        by_family[family(basename)].append(row)
    for n, message in enumerate(messages, 1):
        body = message.get("say", "")
        found = ATTACHMENT.findall(body)
        normalized = re.sub(r"\btype[\s_-]+([123])\b", r"type\1", body.lower())
        normalized = re.sub(r"\bround[\s_-]+trip\b", "roundtrip", normalized)
        words = re.sub(r"[^a-z0-9]+", " ", normalized)
        topics = [t for t in TOPICS if re.search(rf"\b{t}\b", words)]
        mid = f"M{n:03d}"
        index.append(dict(id=mid, time=message.get("time"), role=message.get("role"),
                          model=message.get("model"), text_sha256=sha256(body.encode()),
                          characters=len(body), topics=topics, attachments=found,
                          summary="; ".join(topics[:5]) or "general research exchange"))
        for name in found:
            candidates = by_name.get(name.casefold(), [])
            mode = "exact_basename"
            if not candidates:
                candidates = by_family.get(family(name), [])
                mode = "numbered_filename_family"
            attachments.append(dict(message_id=mid, historical_name=name,
                status="resolved" if len(candidates) == 1 and mode == "exact_basename" else
                       "ambiguous" if candidates else "missing",
                candidates=[dict(id=r["id"], path=r["path"], sha256=r["sha256"])
                            for r in candidates[:20]], candidate_count=len(candidates),
                lookup=mode + " across files and safe ZIP members; family match does not establish run pairing"))
    return index, attachments


def main() -> None:
    OUTPUT.mkdir(exist_ok=True)
    rows = inventory()
    idx, attachments = conversation(rows)
    for name, items in (("inventory.jsonl", rows), ("conversation_index.jsonl", idx)):
        (OUTPUT / name).write_text("".join(json.dumps(x, ensure_ascii=False) + "\n"
                                           for x in items))
    (OUTPUT / "attachment_map.json").write_text(json.dumps(attachments, indent=2, ensure_ascii=False) + "\n")
    groups = collections.defaultdict(list)
    for row in rows:
        if row.get("sha256"):
            groups[row["sha256"]].append(row["id"])
    snapshots = ("vm_offline_project", "vm_offline_project_2",
                 "vm_offline_project_finished_decoder", "vm_offline_project_hostcalls",
                 "vm_offline_project_replay", "vm_offline_project_hybrid",
                 "vm_offline_project_roundtrip", "vm_type3_dynamic_crypto_project",
                 "mrr_generator_project", "consistent_flow_project",
                 "consistent_flow_project_full", "consistent_flow_project_type1")
    snapshot_files = {}
    for snapshot in snapshots:
        prefix = f"src-orig/{snapshot}/"
        snapshot_files[snapshot] = {r["path"][len(prefix):]: r["sha256"] for r in rows
            if r["kind"] == "file" and r["path"].startswith(prefix)
            and not any(x in r["path"] for x in ("/__pycache__/", "/.pytest_cache/"))}
    comparisons = []
    for old, new in zip(snapshots, snapshots[1:]):
        a, b = snapshot_files[old], snapshot_files[new]
        common = set(a) & set(b)
        comparisons.append({"from": old, "to": new, "relationship": "candidate_sequence_not_proven",
            "same_path_identical": sum(a[p] == b[p] for p in common),
            "same_path_changed": sum(a[p] != b[p] for p in common),
            "removed_paths": len(set(a) - set(b)), "added_paths": len(set(b) - set(a))})
    graph = {"content_identity_groups": {h: ids for h, ids in groups.items() if len(ids) > 1},
             "snapshot_comparisons": comparisons,
             "note": "Shared digest proves identical content, not historical derivation. Candidate snapshot order needs conversation corroboration."}
    (OUTPUT / "provenance_graph.json").write_text(json.dumps(graph, indent=2) + "\n")
    print(json.dumps({"files_and_members": len(rows), "messages": len(idx),
                      "attachment_mentions": len(attachments),
                      "attachment_status": dict(collections.Counter(a["status"] for a in attachments)),
                      "duplicate_groups": len(graph["content_identity_groups"])}, indent=2))


if __name__ == "__main__":
    main()
