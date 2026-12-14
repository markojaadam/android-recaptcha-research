"""Validate the repository's published derived evidence without private inputs."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def validate() -> dict:
    isa = json.loads((DATA / "fixed_vm_isa.json").read_text())
    host = json.loads((DATA / "host_call_summary.json").read_text())
    image = json.loads((DATA / "vm_image_metadata.json").read_text())
    claims = json.loads((DATA / "claim_status.json").read_text())["claims"]
    catalog = (ROOT / "docs" / "OPCODE_CATALOG.md").read_text()
    variants = isa["variants"]
    selectors = [selector for item in variants for selector in item["selectors"]]
    checks = {
        "isa_partition": len(variants) == isa["variant_count"] == 66
            and len(selectors) == isa["selector_count"] == 89
            and sorted(selectors) == list(range(-89, 0))
            and len({(v["family"], v["variant"]) for v in variants}) == 66,
        "catalog_matches_derived_isa": all(
            f'| {v["family"]} | {v["variant"]} | {", ".join(map(str, v["selectors"]))} | `{v["mnemonic"]}` |'
            in catalog for v in variants),
        "host_histogram": host["event_counts"]["host_call"] == 219
            and host["event_counts"]["invocation_start"] == 3
            and host["event_counts"]["invocation_end"] == 3
            and sum(host["method_family_counts"].values()) == 219
            and host["unique_method_descriptors"] == 58
            and host["sequence_monotonic"] is True,
        "claim_status_map": all(claims.get(name) == status for name, status in {
            "published_derived_evidence_matches_corpus": "PUBLIC_REPRODUCED",
            "fixed_build_isa_catalog": "PRIVATE_REPRODUCED",
            "raw_vm_reader_exact_bytes": "PRIVATE_REPRODUCED",
            "fixed_vm_host_replay": "PRIVATE_REPRODUCED",
            "altered_host_negative_control": "NEGATIVE_CONTROL_REPRODUCED",
            "paired_type3_21_roundtrip": "PRIVATE_REPRODUCED",
            "trace_8187": "RECORDED_NOT_RERUN",
            "vm_matrix_11": "RECORDED_NOT_RERUN",
            "exact_mrr_11833": "RECORDED_NOT_RERUN",
        }.items())
            and {f["check"]: f["status"] for f in json.loads(
                (ROOT / "reports" / "validation_manifest.json").read_text())["findings"]} == claims,
        "image_metadata": image["raw_header"]["length"] == 40282
            and image["decoded_length"] == 40282
            and image["raw_header"]["compatible_with_documented_build"] is True
            and len(image["decoded_sha256"]) == 64,
    }
    return {"tier": "public_derived_evidence", "network_used": False,
            "checks": {name: "PUBLIC_REPRODUCED" if passed else "MISMATCH"
                       for name, passed in checks.items()},
            "reported_private_execution_claims": {k: claims[k] for k in (
                "raw_vm_reader_exact_bytes", "fixed_vm_host_replay",
                "altered_host_negative_control", "paired_type3_21_roundtrip")},
            "recorded_not_rerun": [k for k, v in claims.items() if v == "RECORDED_NOT_RERUN"]}


def main() -> int:
    result = validate()
    print(json.dumps(result, indent=2))
    return 0 if all(value == "PUBLIC_REPRODUCED" for value in result["checks"].values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
