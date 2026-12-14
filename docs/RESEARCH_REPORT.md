# Android reCAPTCHA VM and signal pipeline

## Scope

This study follows the Android client path that turns an MRI configuration response and local device state into VM-produced signals, two MLG telemetry requests, and an MRR request. The work was carried out across 15–22 July 2026 using runtime instrumentation, decompiled control flow, paired protobuf captures, VM traces, and offline execution. The measured behavior belongs to the studied client and VM builds. No server scoring rule or acceptance decision is inferred from local byte equality, and reCAPTCHA is not interchangeable with Play Integrity.

The first question was whether an obfuscated Java class explained opaque protobuf fields. It was an array-backed protobuf writer. It showed how fields were serialized, but the values were already present when the writer received them. The investigation therefore moved from serialization toward record construction, VM loading, signal generation, and the Android/JVM calls made during execution.

## Investigation method

We traced calls at progressively narrower boundaries. Early hooks on the protobuf writer and schema code established message and record shapes but often produced no output or excessive logging. Hooks at record construction exposed the distinction between Type-2 and Type-3 inputs. A capture pair was rejected after it became clear that its MRI and MRR belonged to different sessions. Broad Type-3 hooks were slow and sometimes crashed the process, so later probes targeted the provider handoff, decoded VM image, return value, and reflection boundary.

For VM analysis, one image was held fixed across consecutive runs. The reader-decoded image was compared against an in-process dump, then instruction traces and class-level behavior were used to recover PC units, inline operands, stack and frame semantics, and selector aliases. Host calls were logged at `Method.invoke` while a VM reflection instruction was active, preserving the already-converted arguments and the VM wrapper pushed after the call. A strict replay used the same VM instance for bootstrap, setup, and Type-3, because setup modifies persistent global state.

The final checks are deliberately separate: parser and catalog checks; exact raw-image decoding; full VM replay against a recorded host environment; a paired Type-3 plaintext/ciphertext comparison; and protocol-flow consistency. A passing result in one layer does not prove a later layer. In particular, a valid protobuf message or exact local MRR serialization does not show that a server trusted it.

## Client and protocol flow

```text
MRI request ──→ MRI response ──→ raw VM image ──→ reader transform
                                           │
                                           └──→ bytecode VM
                                                 ├─ bootstrap exports
                                                 ├─ setup / persistent globals
                                                 ├─ Android and JVM host calls
                                                 └─ Type-3 signal records

MLG request 1 ──→ OK
MLG request 2 ──→ OK
MRR request   ──→ response
   ├─ Type-1 / signal 33: CryptoBase output
   ├─ Type-2 / signal 38 and related client data
   └─ Type-3: VM-produced records
```

The clean captured flow contains two 20-record MLG batches before MRR. This corrected a one-MLG model. MRI field 6 supplies the flow ID, reused in both MLG requests and the MRR signal-38 structure. The site key follows the same cross-message relationship. Four UUID roles must be kept distinct: flow, installation, general telemetry, and MLG. MLG field 8 is not unconditionally an installation ID; its value depends on the event producer. The second MLG request contains 18 Type-3 timing events even though the MRR contains 21 Type-3 signal values. Absence of a timing event does not imply absence of a signal value.

Type-1/signal-33 was initially treated as a possible continuation token. A clean first flow contains a populated Type-1 container. The visible application boundary calls `CryptoBaseClient.execute()` with a nonce and execute ID, decodes the returned payload, normalizes Base64 wrapper fields into byte fields, then embeds them in MRR. This establishes the adapter behavior, not the implementation of the opaque CryptoBase producer.

## VM image, ISA, and runtime

The studied raw image starts with three little-endian 32-bit words: magic `0x0005c7a6`, format `0x04b518e1`, and reader parameter `0x6fee07e0`. The instruction body begins at byte offset 12. External PCs are bit positions, so its first PC is 96. The raw-image transform indexes its eight-byte keystream blocks by absolute image byte position, including the header offset. Resetting the stream at the body would produce different bytes.

The fixed-build ISA contains selectors `-1..-89`, grouped into 66 distinct semantic variants. Selector aliases share a callable; the selector number is not itself a stable cross-build opcode identity. The runtime has tagged EMPTY, OBJECT, LONG, BLOB, LIST, CALLABLE, and DOUBLE values. Its sparse stack tracks logical depth separately from backing storage; pop clears a slot rather than shrinking the array. Positive offsets address values from the top, negative offsets address slots from the bottom. Frames carry a return PC, stack base, and cleanup discriminator. Calls write into a preallocated return slot. The initial global stack has 89 selector callables followed by null slots, for depth 681.

The fixed bootstrap at PC 96 returns three entrypoints: setup at `276096`, Type-3 at `227752`, and a small health path at `25672`. The VM instance persists across exported invocations. Setup creates context used by Type-3; a fresh Type-3-only run cannot stand in for the captured sequence. The complete [runtime model](VM_ISA_AND_RUNTIME.md) and [opcode catalog](OPCODE_CATALOG.md) give the operation-level details.

## Host boundary and Type-3 records

The Type-3 path invokes Android and JVM methods through reflection. The three-invocation run contains 219 host-call events across 58 method descriptors, including clock reads, class and field lookup, constructors, package information, settings, and context operations. Exact replay compares event order, PC, method shape, target, converted arguments, and result wrapper. Opaque Java object identity is maintained across calls. The strict run executes 7 bootstrap instructions, 544 setup instructions, and 19,180 Type-3 instructions; all 219 host calls are consumed and all invocation results match.

A different copy of the host log still contains 219 calls but changes a URL argument at event sequence 160 (the 156th host call). Strict replay fails there. This is a useful negative control: call counts alone are insufficient to establish that a log belongs with a VM image and execution state.

A paired MRI/MRR run produces 21 Type-3 records. An offline run recovered the VM-dependent signal tuple, executed the VM with a frozen host profile, and compared every regenerated plaintext and ciphertext with the paired request. All 21 pairs matched. The raw VM return and raw wrapper encodings differed in protobuf field order. When regenerated ciphertexts were inserted into the MRR's captured wrapper layout, the container and full 11,241-byte MRR matched exactly. That result is a field-content and layout-preserving round trip; it is not independent generation of the entire request.

## Results

| Result | Check performed | Boundary |
| --- | --- | --- |
| 89 selectors / 66 variants | Complete fixed-build catalog partition, no missing or duplicated selector | Applies to the studied build |
| Raw VM decoding | All 40,282 output bytes equal the decoded image (`8d17f1b9…e252`) | A different image from the host replay |
| VM host replay | Three results equal; 219/219 calls consumed without relaxed matching | Captured host state, one VM image |
| Type-3 paired run | 21/21 plaintexts and ciphertexts equal | Raw wrappers and VM return differ in field order |
| 8,187 instruction events | A zero-issue validation result was recorded during the investigation | Event stream is not paired for a fresh rerun here |
| Eleven VM configurations | An eleven-row comparison was recorded | Eleven independent reruns are still open |
| Exact 11,833-byte MRR | An exact-match result was recorded | Its full independent generator run remains open |

## Limits and implications

The work identifies client-side data flow and substantial VM semantics. It shows which input state and host values must agree for a recorded execution to replay, and which protobuf relationships remain stable across a captured flow. The observed device was rooted or temporarily rooted for instrumentation. This affects what could be inspected locally, but does not establish a transferable token, a server trust decision, a current-build vulnerability, or a Play Integrity result. The Type-1 producer, cross-build VM compatibility, and server-side behavior remain open.
