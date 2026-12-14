# Instruction tracing and strict replay

## Trace acquisition

Early broad Type-3 hooks were slow enough to interfere with the flow, and some missed the relevant dispatch point entirely. The investigation narrowed the capture to VM instruction PCs, the shared crypto helper, root invocation boundaries, and VM-originated `Method.invoke` calls. Fixed-image runs made traces comparable without selector shuffling. A full instruction validation result recorded 8,187 events and 3,017 unique PCs; the event stream for that particular count is not currently bound to an independently rerunnable fixture, so the number is not used as proof of the complete interpreter.

## Replay sequence

The strict replay uses one VM instance and the same three root invocations: bootstrap at PC 96, setup at PC 276096, and Type-3 at PC 227752. It checks every host event in order. The current paired run completes after 7, 544, and 19,180 VM steps and consumes 219 of 219 host events. All three returned tagged results match their recorded counterparts. Relaxed modes that ignore PC or values are useful diagnostics but were not used for this result.

## First-difference analysis

A mismatch report should name the earliest differing instruction or host call, the expected and actual method/argument shapes, and how many calls were consumed before divergence. This is more useful than a final hash mismatch. One attempted replay used a VM from another round and failed at bootstrap export enumeration; correcting the pairing made the exports agree. Another log variant reached event sequence 160 (the 156th host call) and differed in a URL argument even though its event count matched. These are provenance/inputs failures, not evidence that the underlying instruction handler is wrong.

The image decoder, instruction validator, host replay, and final protobuf comparison measure different layers. An exact decoder does not prove host conversion; an exact host replay does not prove all possible device states; matching generated Type-3 ciphertext does not imply server acceptance. The [validation chapter](../06-validation/README.md) keeps these claims separate.
