# VM image, reader, and bootstrap

An MRI response carries a raw VM image. The client reads a three-word header with a plain little-endian reader, constructs a transformed reader for the body, seeks to external PC 96, initializes a selector table once, and executes the bootstrap. The resulting exports are invoked on the same VM instance.

The fixed studied image exposes three exports: setup, Type-3, and a small health path. Selector positions and export PCs are properties of the image/build, not universal constants. The reader transform, bytecode format, and invocation protocol are separate layers. A failure at one layer should not be “fixed” by shifting a PC or borrowing a selector table from a different image.

- [Header and transform](header-and-transform.md)
- [Bytecode reader](bytecode-reader.md)
- [Bootstrap and exports](bootstrap.md)
- [Fixed-build opcode catalog](../OPCODE_CATALOG.md)
