# MRI → MLG → MRR flow

The studied client collects a plaintext MRI request, receives configuration including a VM image, sends telemetry in two MLG batches, then sends MRR with Type-1, Type-2, and Type-3 signal containers.

```text
MRI request → MRI response
MLG request 1 → OK
MLG request 2 → OK
MRR request → MRR response
```

This order matters when identifying shared fields. MRI field 6 is the flow ID used downstream; it cannot be inferred safely from a random MRR or MLG sample from another session. The response includes the raw VM image and Type-2 material. Setup and Type-3 run inside one persistent VM session before the MRR is finalized. Type-1 is obtained at a separate CryptoBase boundary. The two MLG messages represent consecutive batches of one telemetry stream rather than two independent flows.

[Message sequence](message-sequence.md) maps the calls. [Identifiers](identifiers.md) separates four UUID roles. [Protobuf boundaries](protobuf-boundaries.md) explains how field numbers were interpreted.
