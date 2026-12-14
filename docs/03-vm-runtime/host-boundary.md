# Reflection and the Android/JVM host boundary

The VM resolves classes, methods, constructors, and fields through Java reflection. One instruction family performs a reflected `Method.invoke`; its inputs are VM tagged values that are converted to Java targets and argument arrays before the call. The result is wrapped back into a VM value. Both directions matter: comparing only the raw Java return would miss differences in null handling, primitive narrowing, blobs, lists, and object wrappers.

The fixed Type-3 run records 219 reflected host calls across 58 method descriptors. The frequent calls include 42 `System.nanoTime()` reads, 30 class field lookups, 30 reflected field reads, 16 `HashMap.get` calls, and repeated constructor lookup/invocation. Other calls touch package information, settings, resources, audio, process clocks, and Android context. Eight recorded calls produced exceptions. Host values are therefore part of the execution input even though the VM image itself is deterministic.

## Identity and conversion

A returned Java object may later become the target of another method call. Replay assigns it a stable opaque identity, preserving the relationship without pretending to instantiate a real Android object. The strict comparison checks instruction PC, method name and parameter types, target identity/value, converted arguments, and the post-call VM wrapper. The declaring class is treated carefully because inherited reflected methods can report a different declaring owner than the class used for lookup.

Constructor invocation requires its own argument conversion path, including nested arrays. Field access returns values under the same tagged wrapper rules. An exception is an outcome of the host call, not a missing value; its class and handling path affect whether the VM continues or unwinds.

## Recording lessons

Several instrumentation failures informed this model. Obfuscated classes reuse short names such as `zza` and `zzb` for fields and methods; a Frida property access can therefore select the wrong member. Explicit overload binding avoided `TypeError: not a function`. Java byte arrays were read through reflection length/get rather than assuming a wrapper's `.length` behaved like a Java array. Recording the actual `Method.invoke` boundary, scoped to the active VM reflection instruction and Java thread, captured converted arguments more reliably than attempting to reconstruct them from four stack entries before the call.

A usable log must have complete invocation boundaries, no missing call results, and no embedded recorder errors. The studied strict log satisfies those preconditions. A log with the same 219-call count but a modified URL argument fails value comparison, illustrating why event count alone is weak evidence.
