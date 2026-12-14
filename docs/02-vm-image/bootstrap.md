# Bootstrap, selector table, and exports

## One-time initialization

On first use, the fixed VM pushes selectors `-1..-89` into stack slots 0–88. Aliases retain callable identity. Slots 89–680 are initialized as object-tagged null values, bringing logical stack depth to 681. Initialization runs once per VM instance; exported calls reuse these globals and the frame stack. Reinitializing before each export would discard setup state and change Type-3 behavior.

## Default bootstrap

The default entry PC is 96. In the fixed run it executes seven instructions and returns three entrypoints:

| Entrypoint | Observed role |
| ---: | --- |
| `276096` | Setup and environment initialization |
| `227752` | Type-3 signal path |
| `25672` | Health path returning UTF-8 `done` |

These PCs belong to the fixed image. Another shuffled image can return different positions. Export discovery must execute the image's bootstrap rather than assume this list.

## Invocation protocol

An exported call seeks to its entry PC, pushes the supplied argument and a null return slot, then pushes a root frame. Dispatch continues until the frame stack is empty. The return value is read from the preallocated slot and converted through the tagged-value model. An ordinary call writes into a caller-provided result slot; it does not simply leave a new value at the top of the stack.

The setup export populates a context map with Android/application state used later by Type-3. Starting Type-3 on a fresh instance reaches a map lookup before those values exist. The complete strict replay therefore invokes bootstrap, setup, and Type-3 in sequence on one VM. Its instruction counts were 7, 544, and 19,180, respectively.
