# Mismatches and unresolved checks

| Check | Current observation | Next discriminating test |
| --- | --- | --- |
| Modified 219-event host log | Strict replay diverges at event sequence 160 (the 156th host call) on a URL argument | Keep the VM and host-event log bound to one run; compare at the first event |
| 8,187 instruction events | A zero-issue validator result was recorded; its exact event stream is not paired for a fresh run | Repeat instruction-level validation with the matching decoded image and event stream |
| Eleven VM configurations | An eleven-row comparison was recorded | Repeat each row with its MRI response, VM image, and paired Type-3 output |
| Independent 11,833-byte MRR | An exact result was recorded | Repeat full construction with all paired MRI, profile, timing, and Type-1 inputs |
| Type-1 producer | Adapter and wrapper conversion are known; opaque token algorithm is not | Controlled boundary observations with varied nonce and execute ID |
| Server acceptance | No decision follows from local byte equality | Requires a separately scoped server-side observation; not part of offline validation |

A paired 21-record Type-3 run has been repeated: its plaintexts and ciphertexts match, while raw wrapper bytes and raw VM return differ in protobuf field order. Retaining the MRR layout yields exact bytes; that difference remains visible rather than being hidden under a single success label.
