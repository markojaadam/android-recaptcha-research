# Android client architecture

The studied client receives a VM image and Type-2 material in the MRI response, runs the image against Android/JVM state, records MLG telemetry in two batches, and assembles an MRR with Type-1, Type-2, and Type-3 containers. Generic protobuf writers sit at the serialization edge; each signal type has a different producer.

```text
MRI request ──→ MRI response
  │              ├─ challenge and Type-2 material
  │              └─ raw VM image
  │                    └─ transformed reader → bytecode VM
  │                         ├─ bootstrap exports
  │                         ├─ setup / persistent globals
  │                         ├─ host reflection → Android/JVM
  │                         └─ Type-3 records
  └─ shared flow ID, site key, package metadata

MLG batch 1 → OK → MLG batch 2 → OK → MRR(Type-1, Type-2, Type-3)
```

## Android call and naming boundary

The Android path combines coroutine/provider handoff, message builders, VM execution, reflection, CryptoBase, and protobuf serialization. Obfuscated `com.crypto.internal` class names in parts of the analysis are a working namespace, not a basis for blindly renaming every class. A Kotlin metadata service class uses a `recaptchabase` namespace in one view and `cryptobase` in another; that relation is local to the class and its call sites. It does not turn a generic protobuf runtime class into application-specific code. This distinction prevented the initial encoder investigation from being mistaken for the signal algorithm.

## VM boundary

The VM image is supplied through MRI. A plain header reader selects a transformed reader for the body. The bytecode VM initializes a fixed-build selector table, obtains exports, and uses one persistent instance for setup and Type-3. Its own values and frames are deterministic only after the Android/JVM host boundary is modeled. The [VM image](02-vm-image/README.md) and [runtime](03-vm-runtime/README.md) chapters detail this split.

## Protocol boundary

MRI field 6 and field 1 define flow ID and site key used downstream. MLG events record timing and environment with separate flow, installation, telemetry, and MLG identifiers. MRR assembles Type-1 CryptoBase output, Type-2 client/request signals, and Type-3 VM output. The [flow](01-flow/README.md), [signals](04-signals/README.md), and [telemetry](05-telemetry/mlg-batches.md) chapters map the fields and event order.

## Measured limit

The architecture explains client-side construction and offline replay for studied runs. It does not expose server scoring or establish compatibility with every client/VM build.
