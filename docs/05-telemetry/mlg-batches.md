# Two MLG telemetry batches

The clean sequence contains two MLG requests before MRR, each with 20 event records. They share flow ID (field 2), MLG ID (field 14), environment, and event version 2 (field 19). The observed layout is consistent with consecutive chunks of one event stream at a 20-record batch limit. The limit is inferred from this flow, not proven as a universal protocol rule.

An event carries a numeric type in field 1, duration in field 3 when nonzero, mode in field 4 (observed value 1), optional extra bytes in field 5, environment in field 6, timestamp in field 7, a producer-specific UUID in field 8, optional signal ID in field 18, and version in field 19. The generic numeric event types are retained as numbers because their semantic names were not established by the capture.

## Request 1: bootstrap and Type-2 collection

| Index | Event type | Signal ID | Field-8 role |
| ---: | ---: | ---: | --- |
| 0–3 | 4, 52, 47, 20 | — | Telemetry ID |
| 4 | 34 | 10 | Telemetry ID |
| 5–6 | 41, 30 | — | Telemetry ID |
| 7 | 34 | 25 | Telemetry ID |
| 8 | 28 | — | Telemetry ID |
| 9 | 34 | 11 | Telemetry ID |
| 10 | 37 | — | Telemetry ID |
| 11–12 | 34, 34 | 2, 38 | Telemetry ID |
| 13 | 48 | — | Telemetry ID |
| 14 | 35 | 11 | Installation ID |
| 15–16 | 34, 39 | 17, — | Telemetry ID |
| 17–19 | 35, 35, 35 | 10, 25, 17 | Installation ID |

Event 30 at index 6 has optional field 5; in the analyzed capture it decoded as a small nested message with field 1 string `"1"`, field 2 value 92, and field 7 value 100. That observation does not establish a general meaning for event 30.

## Request 2: final build and Type-3 timing

Index 0 is generic event type 32 and uses the telemetry ID. Index 1 is event type 35 for signal 38 and uses the installation ID. Indexes 2–19 are event type 44 Type-3 timings and also use the installation ID. Their signal IDs, in order, are `12, 22, 18, 11, 34, 28, 21, 36, 30, 16, 15, 10, 29, 32, 23, 13, 8, 27`.

The MRR carries 21 Type-3 values. The IDs `20, 19, 9` have values in MRR but no timing event in these two MLG batches. Equating the telemetry event count with signal count would therefore be wrong. The MLG field-8 split is 16 telemetry/4 installation in request 1 and 1 telemetry/19 installation in request 2.
