# Validation matrix

| Claim | Status | Exact scope |
| --- | --- | --- |
| 89 selectors / 66 variants | Checked | Fixed-build table forms a complete selector partition |
| Raw VM transform | Checked | 40,282 decoded bytes equal the corresponding decoded image |
| VM host replay | Checked | Three invocations, 7/544/19,180 instructions, 219/219 host calls, all results equal |
| Type-3 paired record content | Checked | 21 signal IDs, plaintexts, ciphertexts, and re-encryption relationships equal |
| Raw Type-3 wrapper / VM return | Mismatch explained | Same content, different protobuf field order |
| Layout-preserving MRR rebuild | Checked | 11,241 bytes equal after retaining wrapper layout and replacing ciphertexts |
| 8,187 instruction trace events | Recorded; rerun open | Zero-issue validator result, but exact event stream is not paired for this check |
| Eleven shuffled VM comparisons | Recorded; rerun open | Eleven-row result matrix, no eleven-run independent repeat here |
| Independent 11,833-byte MRR result | Recorded; rerun open | Exact result recorded; complete paired inputs still required |
| Server acceptance | Unknown | Not determined by offline checks |

See [validation strategy](06-validation/README.md) for layer boundaries and [reproduction report](../reports/REPRODUCTION_REPORT.md) for commands and fixture digests. The five local tests check the real fixed-build table, VM header, host log, MRI wire format, and malformed-input handling. A separate original-project pytest suite could not start in this environment because `pytest` was unavailable; its status is not merged with the five passing local tests.
