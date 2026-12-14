# Android reCAPTCHA: VM and signal pipeline

Technical study of the Android client flow from the MRI configuration response to VM execution, device signals, MLG telemetry, and MRR assembly. The investigation combines Android runtime tracing, decompiled control flow, protobuf inspection, bytecode analysis, and offline execution against captured runs from July 2026.

## Flow at a glance

```text
MRI request ──→ MRI response (VM image)
                   │
                   └──→ VM bootstrap → setup → Type-3 signals
                                      │
                         Android/JVM host calls

MLG request 1 → OK
MLG request 2 → OK
MRR request   → response
   ├─ Type-1: CryptoBase payload
   ├─ Type-2: request and client signals
   └─ Type-3: VM-produced signals
```

The protobuf encoder encountered at the start of the investigation writes the message wire format; signal values are produced earlier in the call chain. In the studied VM build, 89 selectors map to 66 semantic variants. A strict offline replay executes bootstrap, setup, and Type-3 with 219 recorded host calls. A paired run reproduces the plaintext and ciphertext of 21 Type-3 records. These results describe client-side behavior; server scoring and acceptance are outside the measured scope.

## What is public / what is not

This repository publishes the research narrative, the fixed-build opcode catalog, [curated evidence](data/), bounded offline inspectors, and self-contained checks. The public checks verify the 89-selector/66-variant partition, its correspondence with the catalog, the 219-call aggregate histogram, and VM image metadata. Run them from a clean checkout:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_public.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```

The VM interpreter, raw-image decoder, reflection/host replayer, paired captures, and record-level Type-3 comparison implementation used for the measured execution results remain in the owner-side research corpus. Their 219-call replay, 21-record ciphertext equality, and exact image decode are **private-reproduced findings**; the published aggregates do not independently reproduce those executions. The 8,187-event trace, eleven-image comparison, and independent 11,833-byte MRR result remain recorded results awaiting a complete paired rerun. No public production VM or token generator, server acceptance, Play Integrity equivalence, or Google vulnerability is claimed.

`src/recaptcha_research/` contains bounded readers for VM headers, protobuf wire fields, ISA tables, host-call logs, and byte differences. [Reproduction details](reports/REPRODUCTION_REPORT.md) separate public commands from owner-side checks.

## Documentation

The [full table of contents](docs/README.md) follows the investigation from the first protobuf question to the final validation. Main entry points:

| Document | What it covers |
| --- | --- |
| [Research report](docs/RESEARCH_REPORT.md) | Method, architecture, findings, and limits |
| [Research chronology](docs/RESEARCH_CHRONOLOGY.md) | Experiments, failed approaches, and corrections by date |
| [Architecture](docs/ARCHITECTURE.md) | Android call path, protocol messages, VM, and host boundary |
| [VM ISA and runtime](docs/VM_ISA_AND_RUNTIME.md) | Image reader, PC units, values, frames, and replay |
| [Opcode catalog](docs/OPCODE_CATALOG.md) | All 89 selectors and 66 variants for the studied build |
| [Protocol and signal findings](docs/PROTOCOL_AND_CRYPTO_FINDINGS.md) | MRI/MLG/MRR relationships and Type-1/2/3 boundaries |
| [Validation matrix](docs/VALIDATION_MATRIX.md) | Exact checks, observed results, and unresolved claims |
