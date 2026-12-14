# Open questions and boundaries

- **VM build variation.** The 89-selector/66-variant mapping is exact for a studied build. Other shuffled images may change selector positions, helper code, host calls, or signal schemas. Eleven configurations were compared during the investigation, but the complete paired reruns remain open.
- **Instruction trace pairing.** A zero-issue 8,187-event validation result exists, while its precise event stream is not currently paired for another run. The separate strict host replay is complete for one image and log.
- **Type-1 producer.** The application-side CryptoBase call and wrapper normalization are known; the opaque token-generation algorithm behind the boundary is not.
- **Independent MRR generation.** One paired 21-record run gives exact signal plaintexts/ciphertexts and an exact MRR after preserving its layout. A separately recorded 11,833-byte independent-generation result still needs a complete repeat with paired inputs.
- **Server behavior.** No local image, trace, or protobuf equality establishes a server trust decision, scoring rule, token transferability, or a Play Integrity property.
- **Device context.** The instrumented device was rooted or temporarily rooted. Observations from that environment need not generalize to every stock device or current client build.
