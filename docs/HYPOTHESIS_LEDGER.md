# Hypotheses, tests, and corrections

| Initial explanation | Discriminating observation | Outcome |
| --- | --- | --- |
| The obfuscated array writer encrypts the fields | It writes tags, varints, and byte strings after values are supplied | Rejected as the signal producer |
| One Type-2 key explains Type-3 | Type-3 follows VM execution and a separate `zzn` stream relationship | Rejected |
| Similar MRI/MRR names identify one run | Mixed-session pairs produced invalid decodes and conflicting VM results | Rejected; pair by identifiers, digests, and context |
| The MRI response only supplies static parameters | Its field structure contains a VM image extracted and executed locally | Rejected |
| External PC is a byte offset | Decoder and trace require bit units; PC 96 is byte offset 12 | Rejected |
| The body transform starts at stream offset zero | Exact image equality requires absolute image byte positions | Rejected |
| One selector is one unique operation | 89 selectors partition into 66 variants with aliases | Rejected for fixed build |
| A fresh VM can run Type-3 alone | Setup populates persistent global state read by Type-3 | Rejected |
| Reflection calls can be replayed as plain strings | Identity, converted arguments, exceptions, and VM wrappers affect results | Rejected |
| The Type-3 tuple should be selected from MRR | VM-generated wrappers and `zzn` calls can identify it before MRR validation | Corrected procedure |
| Type-1 is only a continuation token | A clean first flow includes populated current-flow signal 33 | Rejected |
| One MLG follows MRR | Clean sequence has two 20-event MLG requests before MRR | Rejected |
| Every MLG field-8 UUID is installation ID | General events use telemetry ID; signal-build events use installation ID | Rejected |
| Exact local MRR bytes imply server trust | Local serialization has no measured server decision | Open, unsupported |
