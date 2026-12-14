"""Derive reviewable aggregate evidence from the owner-side corpus (private tier)."""
from __future__ import annotations

import argparse
import collections
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SOURCE = ROOT.parent / "src-orig"
sys.path.insert(0, str(ROOT / "src"))
from recaptcha_research.cli import digest, host_log_summary, isa_summary, vm_header  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare published data with private source without rewriting")
    args = parser.parse_args()
    project = SOURCE / "consistent_flow_project_type1"
    catalog = project / "fixed_vm_isa.json"
    semantics = project / "opcode_semantics.json"
    summary = isa_summary(catalog, semantics)
    if (summary["selector_count"], summary["variant_count"],
            summary["semantic_selector_coverage"]) != (89, 66, True):
        raise ValueError("ISA source coverage mismatch")
    variants = json.loads(semantics.read_text())["variants"]
    safe_variants = [{key: item[key] for key in ("family", "variant", "selectors", "mnemonic", "operands", "category", "summary")}
                     for item in sorted(variants, key=lambda x: (x["family"], x["variant"]))]
    host = SOURCE / "vm_offline_project_hostcalls" / "vm_host_calls.log.orig"
    host_summary = host_log_summary(host)
    histogram = collections.Counter()
    for line in host.read_text().splitlines():
        if line.startswith("[VMHOST] {"):
            event = json.loads(line[len("[VMHOST] "):])
            if event.get("type") == "host_call":
                method = event["method"]
                histogram[f'{method["owner"]}.{method["name"]}'] += 1
    # Method names are already published in the catalog; no arguments or event order.
    data = ROOT / "data"
    data.mkdir(exist_ok=True)
    documents = {
        "fixed_vm_isa.json": {"schema": 1, "selector_count": 89, "variant_count": 66,
                              "source_sha256": {"catalog": digest(catalog), "semantics": digest(semantics)},
                              "variants": safe_variants},
        "host_call_summary.json": {"schema": 1, "event_counts": host_summary["event_counts"],
                                   "unique_method_descriptors": host_summary["unique_method_descriptors"],
                                   "sequence_monotonic": host_summary["sequence_monotonic"],
                                   "method_family_counts": dict(sorted(histogram.items())),
                                   "source_sha256": digest(host)},
        "vm_image_metadata.json": {"schema": 1, "raw_header": vm_header(SOURCE / "vm_raw.bin"),
                                   "decoded_length": (SOURCE / "vm_decoded_offline.bin.bak").stat().st_size,
                                   "decoded_sha256": digest(SOURCE / "vm_decoded_offline.bin.bak")},
    }
    for name, payload in documents.items():
        path = data / name
        if args.check:
            if json.loads(path.read_text()) != payload:
                raise ValueError(f"derived evidence mismatch: {name}")
        else:
            path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    print("derived evidence matches private corpus" if args.check else "prepared public ISA, host histogram, and VM image metadata")


if __name__ == "__main__":
    main()
