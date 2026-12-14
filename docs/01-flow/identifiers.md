# Four identifier roles

| Identifier | MRI | MLG | MRR | Lifetime in the studied flow |
| --- | --- | --- | --- | --- |
| Flow ID | Request field 6 | Field 2 in both requests | Type-2 signal-38 field 6 | One MRI → MLG → MRR sequence |
| Installation ID | Absent | Field 8 on MRR-produced events | Outer body and signal containers | Installation/session state |
| Telemetry ID | Absent | Field 8 on bootstrap/general events | Absent | General MLG telemetry |
| MLG ID | Absent | Field 14 in both requests | Absent | One paired MLG sequence |

All four values were UUIDv4 strings in the clean captured flow. Similar syntax does not make them interchangeable. In particular, MLG field 8 is **producer-specific**: request 1 used the telemetry ID for 16 events and installation ID for four; request 2 used telemetry ID once and installation ID 19 times. Naming field 8 `installation_id` throughout would hide this change in producer context.

The site key is not one of these UUIDs. MRI request field 1 supplies it; the same value appears in the MLG environment and MRR outer field 3 and signal-38 field 1. The flow ID and site key are therefore useful consistency checks when deciding whether captures belong to one run. They are not sufficient by themselves to establish that VM state, clocks, and device signals also match.

The clean-flow comparison corrected an earlier model that invented a new flow ID at MRR generation time. The MRI request is authoritative for the shared flow ID. An override may be used for testing only if it equals MRI field 6.
