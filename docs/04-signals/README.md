# Three signal producers in MRR

The MRR combines three containers that share a protobuf envelope but have different producers. They should not be modeled as one encryption routine.

| Container | Producer established in the study | What was measured |
| --- | --- | --- |
| Type-1 / signal 33 | `CryptoBaseClient.execute()` result, normalized by the application | Current-flow presence and wrapper conversion; opaque producer remains unknown |
| Type-2 | MRI response key and client-generated nonce, plus request/device fields | Six-record set and nonstandard ChaCha-like transformation in analyzed samples |
| Type-3 | MRI-supplied VM executing against Android/JVM state | 21-record pair, VM-derived stream tuple, exact plaintext/ciphertext comparisons |

The protobuf writer serializes all three after their values have been produced. The [Type-1](type1-cryptobase.md), [Type-2](type2.md), and [Type-3](type3.md) chapters describe each boundary and its limits separately.
