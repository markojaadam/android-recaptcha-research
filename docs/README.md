# Documentation index

Start with the [flow overview](01-flow/README.md), then follow the stages in order. The [research report](RESEARCH_REPORT.md) brings the technical results together; the [chronology](RESEARCH_CHRONOLOGY.md) explains how the model changed during the investigation.

## 1. MRI, MLG, and MRR flow

| Document | Subject |
| --- | --- |
| [Flow overview](01-flow/README.md) | Request order and dependencies |
| [Message sequence](01-flow/message-sequence.md) | MRI response, telemetry batches, and final MRR |
| [Identifiers](01-flow/identifiers.md) | Flow, installation, telemetry, and MLG UUID roles |
| [Protobuf boundaries](01-flow/protobuf-boundaries.md) | What wire format reveals and where signal values originate |

## 2. VM image and bytecode

| Document | Subject |
| --- | --- |
| [VM image overview](02-vm-image/README.md) | Loading, transformation, and export discovery |
| [Header and reader transform](02-vm-image/header-and-transform.md) | Three-word header and absolute-position stream |
| [Bytecode reader](02-vm-image/bytecode-reader.md) | PC units, selectors, varints, and byte literals |
| [Bootstrap and exports](02-vm-image/bootstrap.md) | One-time selector table and persistent invocation sequence |
| [Opcode catalog](OPCODE_CATALOG.md) | Fixed-build 89-to-66 selector mapping |

## 3. VM runtime and Android boundary

| Document | Subject |
| --- | --- |
| [Runtime overview](03-vm-runtime/README.md) | Execution model and state |
| [Values, stack, and frames](03-vm-runtime/values-stack-frames.md) | Tags, comparison, addressing, calls, and returns |
| [Reflection and host calls](03-vm-runtime/host-boundary.md) | Object identity, converted arguments, exceptions |
| [Host-call catalog](03-vm-runtime/host-call-catalog.md) | Method families and counts in the 219-call run |
| [Host profile](03-vm-runtime/host-profile.md) | From sequential replay to modeled device state |
| [Trace and replay](03-vm-runtime/trace-replay.md) | Acquisition, strict comparison, and failure cases |

## 4. Signal construction

| Document | Subject |
| --- | --- |
| [Signal overview](04-signals/README.md) | Type-1, Type-2, and Type-3 ownership |
| [Type-1 / signal 33](04-signals/type1-cryptobase.md) | CryptoBase boundary and wrapper normalization |
| [Type-2](04-signals/type2.md) | MRI-owned fields and six-record set |
| [Type-2 record map](04-signals/type2-record-map.md) | Inputs and field placement for the six records |
| [Type-3](04-signals/type3.md) | VM path, 21-record pair, and exactness levels |
| [Type-3 signal catalog](04-signals/type3-signal-catalog.md) | Ordered IDs and decoded value labels |
| [VM-only crypto discovery](04-signals/type3-crypto-discovery.md) | Deriving the tuple before checking MRR |
| [MRR assembly](04-signals/mrr-assembly.md) | Signal containers and levels of byte equality |

## 5. Telemetry and consistency

| Document | Subject |
| --- | --- |
| [Two MLG batches](05-telemetry/mlg-batches.md) | Event plans, 20-record split, and signal timings |
| [MLG event fields](05-telemetry/event-shape.md) | Field roles and conditional presence |
| [Clocks](05-telemetry/clocks.md) | Monotonic and epoch relationships across MLG and MRR |

## 6. Evaluation

| Document | Subject |
| --- | --- |
| [Validation overview](06-validation/README.md) | Repeatable checks and their scope |
| [Byte equality](06-validation/byte-exactness.md) | Image, replay, record, wrapper, and MRR comparisons |
| [Open questions](06-validation/open-questions.md) | Build, Type-1, attachment, and server limits |
| [Hypothesis ledger](HYPOTHESIS_LEDGER.md) | Corrected interpretations |
| [Validation matrix](VALIDATION_MATRIX.md) | Result-by-result status |

The [reproduction report](../reports/REPRODUCTION_REPORT.md) records offline commands and exact results.
