# Type-3: VM-produced signals

## From MRI image to wrappers

The MRI response carries the raw VM image. After decoding the reader transform, bootstrap identifies setup and Type-3 exports. Setup populates persistent global state. The Type-3 export reads that state, invokes Android/JVM methods through reflection, serializes signal plaintexts, and wraps them as encoding-type-3 records. The studied MRR container is a nested protobuf message with a UUID field and repeated record wrappers. A schema-less scan can locate candidates, but a candidate is accepted only after it decrypts consistently with the VM-derived tuple.

The `zzn` operation is a symmetric XOR stream. For a given record, plaintext and ciphertext have the relationship `ciphertext = plaintext XOR stream(seed, key)`. The stream starts at block index zero for each individual encrypted payload. Seed and key are VM/configuration dependent; retaining one tuple from a fixed image would be incorrect for a shuffled MRI image.

## Deriving the tuple without using MRR as a key oracle

The stronger experiment executes the VM under a controlled host profile and records concrete `zzn` calls. It parses the VM's generated Type-3 wrappers and selects the tuple whose stream output matches every generated ciphertext. Only then is the paired MRR used to validate the tuple and locate its Type-3 container. This order matters: choosing a tuple directly from the target MRR and then reporting a successful MRR decode would not independently establish VM behavior.

The recorded eleven-configuration matrix contains a unique tuple and 21 wrapper matches for each shuffled image. Those eleven rows are a result of the July experiments; eleven complete reruns are still open in the current validation set.

## Paired 21-record result and its exactness boundary

For one MRI/MRR pair, offline VM execution and profile mapping produced 21 regenerated records. An independent comparison of the decrypted record files found equal signal IDs, plaintext bytes, and ciphertext bytes for all 21. Both sides re-encrypted their own plaintexts exactly. The raw regenerated wrappers did **not** equal the original wrapper bytes, and the raw VM return did **not** equal the MRR container bytes: protobuf field ordering differed.

The MRR's original wrapper layout was then retained while each ciphertext was replaced with the VM-generated ciphertext. Because all ciphertexts matched, the rebuilt Type-3 container and full 11,241-byte MRR matched the paired request. This verifies record content and layout-preserving assembly. It does not show that the full MRR can be generated without any captured layout or that a server would accept it.

## Generalization boundary

A new VM may change selector positions, helper code, host calls, record schemas, or signal count. An unpaired MRI/MRR may fail even when each message is valid. These are explicit failure conditions, not reasons to substitute a fixed tuple or a different device profile silently.
