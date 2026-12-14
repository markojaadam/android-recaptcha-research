# VM ISA and runtime overview

The studied fixed image maps 89 signed selector values (`-1..-89`) to 66 semantic variants. Some selectors alias one callable. The [complete opcode catalog](OPCODE_CATALOG.md) lists the selector groups, inline operands, and operation summaries. This mapping is build-bound; a different MRI image can move entrypoints, key material, or selector positions.

## Image to instruction stream

The raw image begins with a 12-byte little-endian header. In the fixed image, the words are magic `0x0005c7a6`, format `0x04b518e1`, and reader parameter `0x6fee07e0`. The transformed body reader uses absolute image position in eight-byte keystream blocks. External PC is measured in bits, so byte offset 12 is PC 96. Selector reads are signed bytes; handlers may consume ZigZag signed varints, byte literals, or other inline operands. A 40,282-byte decode matched the reader-decoded image byte-for-byte (`8d17f1b9…e252`). See [header and transform](02-vm-image/header-and-transform.md) and [bytecode reader](02-vm-image/bytecode-reader.md).

## Execution state

Values are tagged EMPTY, OBJECT, LONG, BLOB, LIST, CALLABLE, or DOUBLE. The sparse stack distinguishes logical depth from allocated slots; offsets from top and bottom have different signs. Call frames store return PC, stack base, and cleanup behavior, while functions write into a preallocated result slot. One-time initialization fills 89 selector slots and null globals to depth 681. Setup and Type-3 share that state. See [values, stack, and frames](03-vm-runtime/values-stack-frames.md) and [bootstrap](02-vm-image/bootstrap.md).

## Host calls and validation

The VM resolves Java classes, methods, constructors, and fields and invokes Android/JVM methods through reflection. A strict replay used one VM instance and 219 recorded host calls across bootstrap, setup, and Type-3. It executed 7, 544, and 19,180 instructions in the three invocations, consumed every host event, and matched every result. Target identity, converted argument arrays, exception outcomes, and post-call wrappers are part of the comparison. See [host boundary](03-vm-runtime/host-boundary.md) and [trace/replay](03-vm-runtime/trace-replay.md).
