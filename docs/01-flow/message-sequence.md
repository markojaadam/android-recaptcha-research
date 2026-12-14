# Message sequence and dependencies

## MRI request and response

The MRI request is plaintext protobuf. The fields identified in the studied flow include site key (1), package name (2), app version (3), a Type-2 signal-38 flag (4), flow ID (6), SDK string (7), additional signal-38 flags (9 and 10), installer package (11), and a signal-38 constant (12). The response contains a challenge copied into MRR top-level field 2, a 32-byte Type-2 key, a Type-2 signal-25 value, and a raw shuffled VM image. Field paths in the studied response were `5`, `11.1`, `11.2`, and `13.1`, respectively. Those paths describe one observed message shape; protobuf wire syntax alone cannot guarantee their semantics in another version.

## MLG telemetry before MRR

Two MLG requests follow the MRI response, each with 20 event records. The first is dominated by bootstrap and Type-2 collection telemetry. The second contains a generic event, signal-38 build timing, and 18 Type-3 timing events. Both carry the same flow ID and MLG ID. MLG field 8 alternates between telemetry ID and installation ID according to event provenance. The two server OK responses establish transport progression in the observed flow, not a conclusion about the later MRR trust decision.

## MRR request

The MRR combines the MRI challenge, shared site key and flow ID, installation identity, and signal containers. The Type-2 set appears in the order `10, 25, 17, 11, 38, 2` in the analyzed generator path. Type-3 contributes 21 records. Type-1/signal-33 may be populated in the very first flow; its opaque bytes arrive through CryptoBase, not from the VM. The request's local construction can be checked byte-for-byte, but server response semantics require a separate observation.

## Pairing rule

MRI, VM, telemetry, and MRR must belong to the same run. During the investigation, mixing a VM or MRR from another session produced plausible-looking but contradictory decode results. The practical pairing key is the combination of flow identifiers, exact message bytes, VM image digest, and temporal context; similar filenames are insufficient.
