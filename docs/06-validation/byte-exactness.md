# What “exact” means at each boundary

## Image decode

The 40,282-byte raw VM image was transformed and compared with an in-process reader-decoded image. Every byte matched, with resulting SHA-256 `8d17f1b996309d0c63cdf1d9059ebf9f4074291f66f8456070f4fe7e6802e252`. This verifies the header/reader path for that image. It does not verify opcode handlers or Android host values.

## VM replay

A separate decoded image (SHA-256 `b70011b5c122c5b5282f8f4701f80d0e079398a69d4a492dce7f7bda4843b441`) was replayed against a paired host log. The VM completed three invocations, consumed 219/219 calls, and matched every invocation result without ignoring PCs or values. The two images above have different digests and must not be conflated. A changed log with the same call count failed at event sequence 160 (the 156th host call) on a URL argument; exact call count was insufficient.

## Signal records and protobuf layout

In a paired Type-3 run, all 21 regenerated signal IDs, plaintexts, ciphertexts, and re-encryption checks matched. The generated VM return differed byte-for-byte from the MRR container because protobuf field order differed. Raw wrappers also differed. Rebuilding the original MRR layout with regenerated ciphertexts yielded an exact 11,241-byte result. The layout is part of the input to that comparison, so the outcome should be described as content-exact and layout-preserving, not independent request generation.

## Recorded results awaiting full rerun

A validator result reports 8,187 instruction events and 3,017 unique PCs with zero issues, but the event stream is not currently bound to a complete rerun. An eleven-image matrix and a separate 11,833-byte MRR exact result were recorded during the investigation; their full paired reruns are also open. These numbers remain useful measurements with explicitly narrower validation status.
