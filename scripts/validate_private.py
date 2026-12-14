"""Run repeatable, strictly offline checks against paired private artifacts."""

from __future__ import annotations

import json
import os
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "src-orig"
PROJECT = SRC / "consistent_flow_project_type1"
sys.path.insert(0, str(OUT / "src"))
from recaptcha_research.cli import digest, isa_summary, vm_header  # noqa: E402
from private_host_replay import controls  # noqa: E402


def command(args: list[str]) -> subprocess.CompletedProcess:
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    return subprocess.run(args, cwd=OUT, env=env, text=True, capture_output=True, timeout=90)


def main() -> int:
    findings = []
    exported = command([sys.executable, str(OUT / "scripts" / "prepare_public_evidence.py"), "--check"])
    public = command([sys.executable, str(OUT / "scripts" / "validate_public.py")])
    findings.append({"check": "published_derived_evidence_matches_corpus",
        "status": "PUBLIC_REPRODUCED" if exported.returncode == public.returncode == 0 else "FAILED",
        "result": {"private_projection_check_exit": exported.returncode,
                   "public_validator_exit": public.returncode}})
    catalog = PROJECT / "fixed_vm_isa.json"
    semantics = PROJECT / "opcode_semantics.json"
    result = isa_summary(catalog, semantics)
    findings.append({"check": "fixed_build_isa_catalog", "status": "PRIVATE_REPRODUCED" if
        result["selector_count"] == 89 and result["variant_count"] == 66 and
        result["semantic_selector_coverage"] else "FAILED", "inputs":
        {str(p.relative_to(ROOT)): digest(p) for p in (catalog, semantics)}, "result":
        {k: v for k, v in result.items() if k != "mnemonics"}})

    raw = SRC / "vm_raw.bin"
    expected = SRC / "vm_decoded_offline.bin.bak"
    with tempfile.TemporaryDirectory() as temp:
        decoded = pathlib.Path(temp) / "decoded.bin"
        args = [sys.executable, str(PROJECT / "vmtool.py"), "decode-raw", str(raw), str(decoded)]
        run = command(args)
        equal = run.returncode == 0 and decoded.exists() and digest(decoded) == digest(expected)
        findings.append({"check": "raw_vm_reader_exact_bytes", "status": "PRIVATE_REPRODUCED" if equal else "FAILED",
            "command": "python3 vmtool.py decode-raw <raw-vm> <temporary-output>",
            "inputs": {str(p.relative_to(ROOT)): digest(p) for p in (raw, expected)},
            "result": {"exit_code": run.returncode, "decoded_sha256": digest(decoded) if decoded.exists() else None,
                       "expected_sha256": digest(expected), "byte_equal": equal,
                       "header": vm_header(raw)}})

    vm = SRC / "vm_decoded.offline.bin"
    trace = SRC / "vm_offline_project_hostcalls" / "vm_host_calls.log.orig"
    with tempfile.TemporaryDirectory() as temp:
        report = pathlib.Path(temp) / "replay.json"
        args = [sys.executable, str(PROJECT / "vmtool.py"), "replay-host-trace",
                str(vm), str(trace), "--require-all-calls", "--json-out", str(report)]
        run = command(args)
        payload = json.loads(report.read_text()) if report.exists() else {}
        ok = (run.returncode == 0 and payload.get("ok") is True and
              payload.get("host_calls_consumed") == 219 and
              all(i.get("result_matches") for i in payload.get("invocations", [])))
        findings.append({"check": "fixed_vm_host_replay", "status": "PRIVATE_REPRODUCED" if ok else "FAILED",
            "command": "python3 vmtool.py replay-host-trace <decoded-vm> <original-host-log> --require-all-calls",
            "inputs": {str(p.relative_to(ROOT)): digest(p) for p in (vm, trace)},
            "result": {"exit_code": run.returncode, "invocation_steps":
                [i.get("steps") for i in payload.get("invocations", [])],
                "host_calls_consumed": payload.get("host_calls_consumed"),
                "results_equal": [i.get("result_matches") for i in payload.get("invocations", [])]}})

    altered = SRC / "vm_offline_project_hostcalls" / "vm_host_calls.log"
    negative = controls()
    findings.append({"check": "altered_host_negative_control",
        "status": negative["status"],
        "inputs": {str(p.relative_to(ROOT)): digest(p) for p in (vm, trace, altered)},
        "result": negative})

    mri = SRC / "mri_res.bin"
    mrr = SRC / "mrr_req.bin"
    with tempfile.TemporaryDirectory() as temp:
        target = pathlib.Path(temp) / "roundtrip"
        args = [sys.executable, str(PROJECT / "vmtool.py"), "roundtrip-type3",
                str(mri), str(mrr), str(target)]
        run = command(args)
        report_path = target / "comparison_report.json"
        report = json.loads(report_path.read_text()) if report_path.exists() else {}
        records = report.get("records", {})
        type3 = report.get("type3", {})
        left_path = target / "type3_original_decrypted.json"
        right_path = target / "type3_regenerated_decrypted.json"
        left_records = json.loads(left_path.read_text()).get("records", []) if left_path.exists() else []
        right_records = json.loads(right_path.read_text()).get("records", []) if right_path.exists() else []
        direct_match = (len(left_records) == len(right_records) == 21 and all(
            a.get("signal_id") == b.get("signal_id") and
            a.get("plaintext_hex") == b.get("plaintext_hex") and
            a.get("ciphertext_hex") == b.get("ciphertext_hex") and
            a.get("reencrypts_exactly") is True and b.get("reencrypts_exactly") is True
            for a, b in zip(left_records, right_records)))
        rebuilt = target / "mrr_regenerated.bin"
        ok = (run.returncode == 0 and records.get("count_original") == 21
              and records.get("count_regenerated") == 21
              and records.get("all_plaintexts_match") is True
              and records.get("all_ciphertexts_match") is True
              and direct_match
              and rebuilt.exists() and digest(rebuilt) == digest(mrr))
        findings.append({"check": "paired_type3_21_roundtrip", "status": "PRIVATE_REPRODUCED" if ok else "FAILED",
            "command": "python3 vmtool.py roundtrip-type3 <paired-mri-response> <paired-mrr-request> <temporary-output>",
            "inputs": {str(p.relative_to(ROOT)): digest(p) for p in (mri, mrr)},
            "result": {"exit_code": run.returncode, "records": records.get("count_original"),
                "all_plaintexts_match": records.get("all_plaintexts_match"),
                "all_ciphertexts_match": records.get("all_ciphertexts_match"),
                "independent_record_hex_comparison": direct_match,
                "all_wrappers_match": records.get("all_wrappers_match"),
                "raw_vm_return_equals_container": type3.get("vm_return_matches_mrr_container_bytes"),
                "rebuilt_mrr_equals_input": rebuilt.exists() and digest(rebuilt) == digest(mrr),
                "limitation": "MRR rebuild retains original protobuf layout and replaces record ciphertexts; it is not independent full-request generation."}})

    for name in ("trace_8187", "vm_matrix_11", "exact_mrr_11833"):
        findings.append({"check": name, "status": "RECORDED_NOT_RERUN",
                         "reason": "The result was recorded during the investigation; a complete paired rerun remains open."})
    code = [OUT / "scripts" / "validate_private.py", OUT / "scripts" / "private_host_replay.py",
            OUT / "scripts" / "prepare_public_evidence.py", OUT / "scripts" / "validate_public.py", OUT / "scripts" / "build_evidence.py",
            OUT / "scripts" / "build_catalog.py",
            OUT / "src" / "recaptcha_research" / "cli.py"]
    manifest = {"schema": 2, "python": sys.version.split()[0], "network_used": False,
                "code_sha256": {str(p.relative_to(OUT)): digest(p) for p in code},
                "findings": findings}
    private_path = OUT / "private" / "validation_manifest.json"
    private_path.parent.mkdir(exist_ok=True)
    private_path.write_text(json.dumps(manifest, indent=2) + "\n")
    aliases = {
        "src-orig/consistent_flow_project_type1/fixed_vm_isa.json": "fixed_build_catalog",
        "src-orig/consistent_flow_project_type1/opcode_semantics.json": "fixed_build_semantics",
        "src-orig/vm_raw.bin": "reader_raw_image",
        "src-orig/vm_decoded_offline.bin.bak": "reader_decoded_image",
        "src-orig/vm_decoded.offline.bin": "replay_decoded_image",
        "src-orig/vm_offline_project_hostcalls/vm_host_calls.log.orig": "replay_host_events",
        "src-orig/vm_offline_project_hostcalls/vm_host_calls.log": "modified_host_events",
        "src-orig/mri_res.bin": "paired_mri_response",
        "src-orig/mrr_req.bin": "paired_mrr_request",
    }
    public = json.loads(json.dumps(manifest))
    for finding in public["findings"]:
        if "inputs" in finding:
            finding["inputs"] = {aliases.get(name, "unmapped_input"): value
                                 for name, value in finding["inputs"].items()}
    path = OUT / "reports" / "validation_manifest.json"
    path.write_text(json.dumps(public, indent=2) + "\n")
    claims = json.loads((OUT / "data" / "claim_status.json").read_text())
    if claims["claims"] != {item["check"]: item["status"] for item in findings}:
        raise ValueError("published claim-status map differs from private manifest")
    print(json.dumps({f["check"]: f["status"] for f in findings}, indent=2))
    return 0 if all(f["status"] not in ("FAILED", "MISMATCH") for f in findings) else 1


if __name__ == "__main__":
    raise SystemExit(main())
