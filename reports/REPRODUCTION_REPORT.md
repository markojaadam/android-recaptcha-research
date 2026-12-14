# Offline validation report

## Environment and commands

Validation ran with Python 3.12 and no network access. The commands below run the bounded readers, catalog check, paired VM and Type-3 checks, and five local tests:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/build_catalog.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```

The manifest records fixture roles, SHA-256 digests, code digests, exit status, and exact comparison outcomes without embedding captured bytes. The local test suite completed **5/5 passing**. A separate larger pytest suite could not start in this environment because `pytest` is unavailable; its results are not counted as passes here.

## Completed checks

| Check | Result |
| --- | --- |
| Fixed-build ISA partition | 89 selectors, 66 variants, complete coverage |
| Raw VM reader | 40,282 decoded bytes equal; SHA-256 `8d17f1b9…e252` |
| Strict VM replay | Three invocations, 7/544/19,180 steps, 219/219 host calls, all results equal |
| Paired Type-3 | 21/21 signal IDs, plaintexts, ciphertexts, and re-encryptions equal |
| Rebuilt MRR | 11,241 bytes equal after retaining protobuf layout and replacing ciphertexts |
| Modified host-call log | Strict comparison rejects call 160 on a changed URL argument |

The Type-3 check separately compares the record files' hex bytes; it does not rely only on a single `ok` flag from a summary report. Raw wrappers and the raw VM return are different because of field order. The exact MRR result is therefore described as **layout-preserving**, not independent full generation.

## Still open

The 8,187-event instruction validator result, eleven-image matrix, and independent 11,833-byte MRR result were recorded during the investigation. Their complete paired reruns are not included in this validation report. See the [validation matrix](../docs/VALIDATION_MATRIX.md) and [open questions](../docs/06-validation/open-questions.md).
