# Type-2 records and MRI-owned inputs

The analyzed Type-2 path produces six records in the order `10, 25, 17, 11, 38, 2`. The MRI response provides a 32-byte key and a signal-25 value. The client supplies a 12-byte base nonce. MRI request fields supply the site key, flow ID, package/app metadata, SDK string, installer package, and selected signal-38 constants. Signal 17 uses a positive decimal device identifier. MRR field placement is therefore determined by both sides of the MRI exchange and local state.

## Per-record transformation

The recovered Type-2 implementation uses a 20-round ChaCha-style core with counter 1 but without the usual final state feed-forward. It should not be described simply as standard ChaCha20. A per-signal nonce is formed from the base nonce prefix and Java `BigInteger.toByteArray()` bytes of the signal ID. Wrapper payload placement depends on record class: the analyzed `zzca` form uses protobuf field 6 and `zzbz` uses field 7; field 8 carries the signal ID bytes. These details were necessary to explain why an apparently correct key could still fail to decode a record if the nonce or wrapper class was wrong.

The first successful sample decrypted six Type-2 records. Re-encrypting with the same inputs gave matching bytes for that sample, supporting a symmetric stream relationship. This result is tied to the observed key, nonce, and message layout. It does not explain Type-3, whose records follow the VM's separate `zzn` path.

## Signal 38 as a consistency point

Signal 38 repeats values available in the MRI request: the site key in its field 1 and flow ID in field 6, along with flags/constants corresponding to MRI fields 4, 9, 10, and 12. Comparing these fields across MRI and MRR was a stronger pairing check than looking at protobuf length alone. An independently invented flow ID or site key may yield a well-formed MRR while breaking the observed flow relationship.
