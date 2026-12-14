# VM runtime and Android boundary

The bytecode reader only determines where instructions begin. Reproducing execution also requires tagged values, sparse stack semantics, call frames, persistent global state, Java-compatible numeric conversions, reflection, and a model of host objects. The VM's Android boundary is especially important: a deterministic bytecode interpreter can still produce different Type-3 bytes if its clocks, package metadata, settings, or object identities differ.

The runtime analysis separates three layers:

1. [Values, stack, and frames](values-stack-frames.md): deterministic VM semantics.
2. [Host boundary](host-boundary.md): reflection and Android/JVM values.
3. [Trace and replay](trace-replay.md): how observed execution was checked against the offline machine.

The fixed-build [ISA catalog](../OPCODE_CATALOG.md) identifies 66 variants for 89 selectors. Unsupported behavior must remain explicit when an image or host method falls outside the studied set.
