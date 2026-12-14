# Investigation chronology · 15–22 July 2026

The sequence below records why each experiment was run and what changed after failures. Dates are local to the instrumented device and workstation.

## 15 July · From protobuf bytes to signal construction

We began with an obfuscated Java array encoder and nested protobuf fields containing opaque bytes. Method behavior matched a protobuf array writer: it appended tags, varints, and byte strings into a preallocated buffer. That explained the wire format but not where the opaque field values originated. A first Frida hook scanned calls taking the relevant message types and revealed candidate constructors. Several follow-up hooks produced no output; one failed because a Frida wrapper property was treated as a callable Java method. Hooking the schema writer established the `zzamn` wrapper shape and Type-2 records, while tracing `zzby.zzs` showed the inputs before serialization.

The initial working Type-2 experiment recovered a key/nonce relationship and decrypted six records in a sample. That success did not explain Type-3. Type-3 inputs were nested, and attempts to reuse the Type-2 interpretation yielded invalid wire types and implausible lengths. The next question became whether a separate component supplied Type-3 bytes.

## 16 July · Find the Type-3 producer and VM image

We traced the Type-3 coroutine and provider handoff. Broad hooks were too slow or missed the dispatch window. A targeted hook exposed a VM-related provider and a returned image. A first VM dump crashed the process; a second read selected the concrete byte-array field and produced raw and reader-decoded images. Comparing an MRI response with the dump located the image in the response structure. This changed the model: the MRI response was not merely key material; it configured a program executed locally.

An important pairing error was caught at this stage. Some MRI, MRR, and Type-3 logs sent in one analysis batch came from different rounds. Apparent crypto contradictions from those files were not interpreted as algorithm behavior. Subsequent comparisons kept request pairs and VM images bound to a single execution.

## 17 July · Capture exact boundaries, then stabilize the experiment

Minimal hooks captured the Type-3 handoff, fragment construction, final request assembly, VM return, and protobuf parse points. A number of attempts failed: one receiver could not decode the VM, a combined decoder interfered with capture, and plaintext guesses produced unsupported wire types or lengths inconsistent with the opaque records. A consolidated capture plan separated image bytes, VM return, paired MRR, host state, and validation output.

Holding the same VM image fixed across two consecutive rounds reduced moving parts. A broad instruction trace then recorded thousands of operations. The running estimate of roughly ten thousand instructions was only a progress observation; completed traces and later filtered validation gave more precise counts. The fixed image made it practical to distinguish an actual semantic error from a changed VM configuration.

## 18–19 July · From traces to an interpreter

The instruction stream and a focused crypto-helper trace supported an offline Type-3 decryptor. A 21-record decode and re-encryption experiment showed that the stream operation was symmetric for the paired run. It also exposed the limit of a decryptor: to explain how a request is produced, the VM reader, selector table, stack behavior, and host-dependent values must be modeled.

The first ISA dump script failed on Frida object access and casting. We revised the probes to read the actual callable wrappers, then used decompiled instruction families to determine selector aliases, inline operands, arithmetic order, frame-relative addressing, and typed value behavior. An early small interpreter could decode constants and a crypto helper but stopped at reflection; silently substituting Android values would have made it impossible to tell which semantics were correct.

## 20 July · Close the reader and host-replay gaps

The VM image's three-word header and raw-body transform were recovered. External PC values are bit offsets; the encrypted reader uses absolute image byte positions. An offline decode produced the same bytes as the in-process reader dump. This resolved earlier failures caused by treating PCs as byte offsets or starting the stream at the instruction body.

Host-call logging took several iterations. Early recorders missed results, misread byte arrays, or failed on obfuscated field/method name collisions. Recording the real `Method.invoke` boundary while a VM reflection instruction was active captured converted arguments and post-call VM wrappers. A first replay failed because a VM from another run had slipped into the pairing. With a matching image and host log, bootstrap, setup, and Type-3 completed in one persistent session: 7, 544, and 19,180 steps; 219 of 219 calls consumed; all three results equal. A renamed log with the same event count later failed at event sequence 160 (the 156th host call) on a changed URL argument, demonstrating why strict value comparison matters.

## 21 July · Test shuffled images and protocol assembly

The next experiments extracted VM images from MRI responses rather than assuming a fixed image. The Type-3 tuple was derived from VM execution and checked against MRR only afterward. Several round trips succeeded, and an eleven-configuration result matrix was recorded. That matrix is useful for understanding build variation, while each configuration still needs its own paired inputs for an independent rerun.

We then examined the surrounding flow. The MRI request carries the flow ID and site key used downstream. A clean capture showed two MLG batches before MRR, not a single MLG after it. MLG field 8 alternates between a general telemetry ID and installation ID according to event type. Type-3 timing events cover 18 IDs in the two MLG requests, while the MRR carries 21 Type-3 signal values. The difference is a batching/telemetry observation, not evidence that three signal values were absent.

## 22 July · Type-1 and MRI-driven consistency

A clean first-flow MRR contained a populated Type-1/signal-33 value. The earlier continuation-token explanation was corrected: the current flow calls `CryptoBaseClient.execute()`, decodes its result, and normalizes wrapper fields before embedding them. The opaque producer behind CryptoBase was not recovered. The MRI request was made authoritative for shared identifiers, package metadata, and selected Type-2 constants in the flow model. The investigation ended with a client-side assembly model and offline checks, not a measured server acceptance result.
