# Host profile and replay progression

The first reliable execution boundary was sequential host-call replay: every VM-originated reflected call consumed its recorded result wrapper. This verifies interpreter control flow and argument conversion against one run, but it does not explain where host values come from. The next step was a profile-backed adapter that answered methods from structured device state rather than from the event log.

The profile is grouped by role: basic build/package/locale information; mutable state such as battery, SIM, settings, display, memory, storage, audio, network probes, and clocks; and session values placed in the VM’s persistent context map. The adapter must preserve stable opaque identities for host objects, not merely return equal strings. It must also reproduce Java narrowing, constructor argument arrays, null/void results, and recoverable exceptions.

A development comparison recorded 219/219 host calls emulated by the profile with zero call results replayed, and matching bootstrap, setup, and Type-3 results. That is a stronger host-model result than sequential replay, although the full profile-backed comparison is not part of the current repeatable check set. Scripted clock values in the reference profile were intentional for a deterministic regression; fresh coherent clocks are a separate problem addressed by the [clock model](../05-telemetry/clocks.md).

## Provenance of a frozen profile

A Type-3 MRR container reveals many signal values but not every host input used while collecting them. Package identity, application object metadata, persistent-map sentinels, local socket probe configuration, and 42 nanoTime samples may have to come from other sections, an explicit fixture, a derivation, or a fallback. Profile mapping records each leaf as directly obtained from Type-3, obtained elsewhere, explicitly supplied, derived, or defaulted. A byte-exact result with fallback fields remains a valid result for that specific test, but it does not show that the same state can be inferred from Type-3 bytes alone.

In the repeated 21-record pair, the profile mapping still contained fallback fields. The validation report therefore separates equality of the regenerated signal content from independence of the host profile.
