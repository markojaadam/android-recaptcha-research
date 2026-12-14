# Validation matrix

| Claim | Status | Exact scope |
| --- | --- | --- |
| 89 selectors / 66 variants | `PUBLIC_REPRODUCED` | Fixed-build table forms a complete selector partition |
| Raw VM transform | `PRIVATE_REPRODUCED` | 40,282 decoded bytes equal the corresponding decoded image |
| VM host replay | `PRIVATE_REPRODUCED` | Three invocations, 7/544/19,180 instructions, 219/219 host calls, all results equal |
| Type-3 paired record content | `PRIVATE_REPRODUCED` | 21 signal IDs, plaintexts, ciphertexts, and re-encryption relationships equal |
| Altered host log negative control | `NEGATIVE_CONTROL_REPRODUCED` | Strict replay first diverges at event sequence 160 (156th host call): method, PC, and target agree; arguments differ |
| Host event aggregate | `PUBLIC_REPRODUCED` | Published histogram totals 219 calls and three invocations; original replay remains private |
| VM image metadata | `PUBLIC_REPRODUCED` | Published header, image length, and digests; exact decoding remains private |
| Raw Type-3 wrapper / VM return | Mismatch explained | Same content, different protobuf field order |
| Layout-preserving MRR rebuild | `PRIVATE_REPRODUCED` | 11,241 bytes equal after retaining wrapper layout and replacing ciphertexts |
| 8,187 instruction trace events | `RECORDED_NOT_RERUN` | Zero-issue validator result, but exact event stream is not paired for this check |
| Eleven shuffled VM comparisons | `RECORDED_NOT_RERUN` | Eleven-row result matrix, no eleven-run independent repeat here |
| Independent 11,833-byte MRR result | `RECORDED_NOT_RERUN` | Exact result recorded; complete paired inputs still required |
| Server acceptance | Unknown | Not determined by offline checks |

See [validation strategy](06-validation/README.md) for layer boundaries and [reproduction report](../reports/REPRODUCTION_REPORT.md) for commands, evidence tiers, and fixture digests. Seven public tests run from tracked files alone. One separate owner-side regression covers the real positive and negative host replay. The original-project pytest suite is not counted as a pass.
