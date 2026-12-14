# Clock relationships across MLG and MRR

The Type-3 execution reads multiple clock sources: wall-clock epoch milliseconds, elapsed realtime, uptime, process-start clocks, process CPU time, and 42 `System.nanoTime()` samples representing start/end pairs for 21 signals. These values appear in both VM-produced signal content and MLG timing records, so independent arbitrary clocks can break cross-message consistency even when each protobuf message is individually well formed.

In the clean flow, the Type-3 clock signal recorded uptime 256,305 ms, elapsed realtime 256,306 ms, and epoch time 1,784,717,486,114 ms. The Type-3 MLG timestamps correspond to the same monotonic start samples formatted against a 1970 epoch anchor. The first wall-clock MLG event begins roughly 1.3 seconds before the MRR epoch sample; the signal-38 build event finishes shortly before Type-3 collection.

The relevant model uses one coherent schedule: an epoch anchor, a monotonic anchor, process-relative values, and ordered per-signal start/end samples. Duration is derived from each pair; it is not a uniform increment applied to every signal. The 42 nanoTime calls in the fixed host log corroborate the paired-sample structure. This relationship helps detect a mixed-session capture: a matching flow ID with incompatible monotonic anchors is not a coherent execution.

Clock consistency is still a client-side observation. It does not disclose which timings a server checks, how tolerant it is, or whether a request would be accepted.
