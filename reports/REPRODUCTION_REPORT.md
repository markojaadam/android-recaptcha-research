# Offline validation report

## What is public / what is not

The repository publishes research findings, derived evidence, bounded inspectors, and self-contained checks. The interpreter, raw decoder, host replayer, paired captures, and record-level comparison are owner-side research material. Public checks cover derived properties; execution and byte-equality claims require the private corpus.

## Public checkout

The published code contains bounded inspectors, [curated derived evidence](../data/), and tests. It does not contain the VM interpreter, raw-image decoder, host replayer, Type-3 roundtrip implementation, or captured runs. In a checkout with only tracked files, Python 3.12 and no network access are sufficient:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_public.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```

The public validator checks the complete 89-selector/66-variant partition against the published opcode table, the 219-call method-family histogram and run totals, the claim-status map, and the 40,282-byte image metadata. All five public checks and all seven public tests pass. These are checks of published derived evidence, not execution of the original VM. The owner-side preparation command projects the original ISA semantics, host events, and image header into the published fields; `--check` compares that projection with the checked-in JSON. It retains selector mappings and semantic descriptions, method owner/name counts, event totals, header words, lengths, and digests. It omits original bytecode, decoded bytes, host argument values and order, object identifiers, URLs, request bodies, and device identifiers.

## Owner-side reproducibility

The following commands require the sibling private research corpus (`src-orig/`) and are **not** public-checkout commands:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/prepare_public_evidence.py --check
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_private.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests_private -v
```

The [sanitized manifest](validation_manifest.json) records fixture roles and SHA-256 digests, code digests, exit status, and comparison outcomes. Full input material and detailed diagnostics stay outside the repository. The public data projection matched the corpus; the private suite passed 1/1 tests. Python's standard library suffices for these checks.

| Claim | Status | Measured boundary |
| --- | --- | --- |
| ISA partition and published catalog | `PUBLIC_REPRODUCED` | 89 selectors, 66 variants, complete mapping |
| Host event aggregates | `PUBLIC_REPRODUCED` | 219 calls in 3 invocations; histogram sums to 219 |
| VM image metadata | `PUBLIC_REPRODUCED` | 40,282-byte header and published digests |
| Raw VM transform | `PRIVATE_REPRODUCED` | 40,282 decoded bytes equal; SHA-256 `8d17f1b9…e252` |
| Strict VM replay | `PRIVATE_REPRODUCED` | 7/544/19,180 steps; 219/219 calls; 3 matching results |
| Modified host log negative control | `NEGATIVE_CONTROL_REPRODUCED` | Same VM; CLI exit 3; first mismatch at event sequence 160, the 156th host call; same method, PC and target, differing arguments |
| Paired Type-3 | `PRIVATE_REPRODUCED` | 21/21 IDs, plaintexts, ciphertexts, re-encryptions |
| Layout-preserving MRR rebuild | `PRIVATE_REPRODUCED` | 11,241 equal bytes; original protobuf layout retained |
| 8,187-event trace, 11-image matrix, independent 11,833-byte MRR | `RECORDED_NOT_RERUN` | Complete paired reruns remain open |

The negative CLI stops before emitting its JSON report. The private regression also instruments the same strict replay adapter to identify the first divergent event without publishing its argument values. The recorded `sequence` is a log event number, not a host-call ordinal. Raw Type-3 wrappers and the raw VM return have different field order. The exact MRR comparison is layout-preserving, not independent full-request generation. None of these checks determines server acceptance, Play Integrity equivalence, or a new Google vulnerability.

See the [validation matrix](../docs/VALIDATION_MATRIX.md) and [open questions](../docs/06-validation/open-questions.md) for the claim boundaries.
