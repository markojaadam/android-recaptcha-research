# Type-2 record map

The six analyzed Type-2 records have the order `10, 25, 17, 11, 38, 2`. The first five use wrapper payload field 6 in the studied message; signal 2 uses field 7. Field 8 carries each signal ID as Java `BigInteger.toByteArray()` bytes.

| ID | Input to the plaintext record | Cross-check |
| ---: | --- | --- |
| 10 | Android SDK integer formatted as a string | Matches SDK information supplied in MRI request field 7 |
| 25 | Value supplied in MRI response | Bind to the same MRI response as the VM image |
| 17 | Positive decimal device numeric ID | Distinct from the four UUID roles |
| 11 | Android build identity: manufacturer, model, device, hardware, fingerprint, product, board, brand, ABI list, build time, build ID, bootloader, display, type, tags | Order and Java typed conversions matter |
| 38 | Base64-encoded nested message containing site key, package, app version, flags, SDK, flow ID, installer, constant | Site key and flow ID match MRI and MLG roles |
| 2 | Three numeric fields (1, 3, 6) in the studied configuration | Different wrapper payload field |

Signal 38’s nested fields in order are site key (1), package (2), app version (3), a flag (4), SDK string (5), flow ID (6), two flags (7 and 8), installer package (9), and a constant (10). These are semantic labels assigned by cross-message equality and the client builder path, not by protobuf wire types alone.

The 32-byte Type-2 key comes from MRI response material; a client-generated 12-byte base nonce is adjusted per signal with the signal ID’s Java byte representation. The 20-round stream core omits standard ChaCha feed-forward. A matching key paired with the wrong nonce, ID bytes, or payload field will not reproduce the observed ciphertext. The [Type-2 overview](type2.md) describes the producer boundary and scope of the six-record check.
