# Validation strategy

Each check targets a different layer. Results are reported at the narrowest level supported by the actual comparison, with the first differing offset or event when a check fails.

| Layer | Check | Result |
| --- | --- | --- |
| Catalog | Selector set `-1..-89` partitions into 66 variants | Passed for fixed build |
| Image reader | Raw image decode compared byte-for-byte | 40,282 bytes equal |
| VM and host | Strict three-invocation replay | 219/219 calls consumed; results equal |
| Type-3 content | 21 record IDs, plaintexts, ciphertexts, re-encryption | All 21 equal in one paired run |
| Type-3 wrapper | Raw VM return vs MRR wrapper bytes | Different field order |
| MRR layout | Captured layout with regenerated ciphertexts | 11,241 bytes equal |
| Instruction trace | 8,187-event zero-issue result | Recorded; full event stream not rerun here |
| Cross-image | Eleven configurations | Recorded; complete reruns open |
| Independent MRR generation | 11,833-byte exact result | Recorded; complete paired inputs open |

The [byte-exactness chapter](byte-exactness.md) explains why these checks are not interchangeable. [Open questions](open-questions.md) lists the unresolved cases. Commands and digests for completed offline checks are in the [reproduction report](../../reports/REPRODUCTION_REPORT.md).
