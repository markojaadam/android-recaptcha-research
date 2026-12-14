# Protobuf wire format and semantic boundaries

The first decompiled class examined in this investigation was an array-backed protobuf writer. It serializes tags, varints, fixed-width values, and length-delimited bytes into a destination buffer. A writer can reveal field numbers, wire types, ordering, and sizes. It cannot identify the algorithm that produced an opaque byte string handed to it. Treating the writer as a cryptographic primitive was the first rejected explanation.

The useful procedure was to move one call boundary upstream at a time: identify the message class passed to the writer, find the builder or signal wrapper supplying the value, then trace the producer of that wrapper. For Type-2, this exposed request and signal-specific inputs. For Type-3, it led through a provider handoff to a VM image supplied by MRI. For Type-1, it led to a CryptoBase result followed by protobuf wrapper normalization. These are distinct producers sharing the final MRR serializer.

A length-delimited field may contain UTF-8, nested protobuf, ciphertext, or arbitrary bytes. Recursive decoding is a hypothesis, not a default. During Type-3 work, decoding guessed plaintext as protobuf produced an unsupported wire type; that failure signaled a wrong boundary or wrong session pairing, rather than a novel protobuf wire type. A safe inspector should bound message size and field lengths and report the offset of malformed fields without inventing a schema.

The wire format also does not tell whether two identical-looking UUID strings serve the same purpose. Their roles were established by tracking values across MRI, both MLG requests, and MRR, then comparing the events that carried them. The [identifier map](identifiers.md) records the resulting relationships.
