"""Render the fixed-build ISA catalog as research prose, without raw runtime IDs."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / "src-orig" / "consistent_flow_project_type1"
CATALOG = PROJECT / "fixed_vm_isa.json"
SEMANTICS = PROJECT / "opcode_semantics.json"
OUTPUT = Path(__file__).resolve().parents[1] / "docs" / "OPCODE_CATALOG.md"


def main() -> None:
    entries = json.loads(CATALOG.read_text())["entries"]
    variants = json.loads(SEMANTICS.read_text())["variants"]
    selectors = [entry["selector"] for entry in entries]
    covered = [selector for variant in variants for selector in variant["selectors"]]
    if sorted(selectors) != list(range(-89, 0)) or sorted(covered) != sorted(selectors):
        raise ValueError("Fixed-build catalog and semantic partition disagree")
    lines = [
        "# Fixed-build opcode catalog",
        "",
        "The studied VM image maps 89 signed selector bytes to 66 semantic variants. "
        "Aliases share a variant. This table is tied to the captured build; it does not "
        "assert that another image uses the same selector positions. The operation summaries describe the studied implementation and should be read with the runtime model and validation limits.",
        "",
        f"Catalog SHA-256: `{hashlib.sha256(CATALOG.read_bytes()).hexdigest()}`. "
        f"Semantics SHA-256: `{hashlib.sha256(SEMANTICS.read_bytes()).hexdigest()}`.",
        "",
        "| Family | Variant | Selectors | Mnemonic | Inline operands | Semantics |",
        "| --- | ---: | --- | --- | --- | --- |",
    ]
    for variant in sorted(variants, key=lambda x: (x["family"], x["variant"])):
        text = variant["summary"].replace("|", "\\|").replace("\n", " ")
        lines.append("| {family} | {variant} | {selectors} | `{mnemonic}` | {operands} | {summary} |".format(
            family=variant["family"], variant=variant["variant"],
            selectors=", ".join(map(str, variant["selectors"])),
            mnemonic=variant["mnemonic"],
            operands=", ".join(variant["operands"]) or "—", summary=text))
    lines.extend(["", "Selector identities and run-specific object IDs are deliberately omitted. "
                  "The table documents operations, not a live execution or a server decision.", ""])
    OUTPUT.write_text("\n".join(lines))
    print(f"wrote {len(variants)} variants and {len(selectors)} selectors")


if __name__ == "__main__":
    main()
