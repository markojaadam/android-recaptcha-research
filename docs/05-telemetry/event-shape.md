# MLG event fields

Each MLG request is a repeated sequence of event messages. The analyzed event shape is:

| Field | Wire-level role in the studied flow | Condition |
| ---: | --- | --- |
| 1 | Numeric event type | Present |
| 2 | Flow ID | Present; equals MRI request field 6 |
| 3 | Duration in milliseconds | Omitted when zero |
| 4 | Mode | Observed value 1 |
| 5 | Extra nested bytes | Optional; present on event 30 in request 1 |
| 6 | Environment | Present; contains shared site key and app/device metadata |
| 7 | Timestamp | Present |
| 8 | Producer UUID | Telemetry ID or installation ID according to event type |
| 14 | MLG ID | Shared by both requests |
| 18 | Signal ID | Present on signal-associated events |
| 19 | Event version | Observed value 2 |

Generic event types such as 4, 52, 47, and 20 remain numeric labels: the capture establishes order and fields, not every semantic name. The environment is shared across the two batches. Its site key agrees with MRI and MRR, providing a cross-message consistency check.

A common parsing mistake is to assign one meaning to field 8 for the whole request. Request 1 contains 16 telemetry-ID and four installation-ID events; request 2 contains one telemetry-ID and 19 installation-ID events. The [batch map](mlg-batches.md) identifies which event producers select each role. The [clock chapter](clocks.md) explains timestamps and durations.
