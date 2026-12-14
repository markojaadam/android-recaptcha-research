# Corrective validation patch

## Baseline and result

The starting public tree had one reachable Git commit (`cf96b5f`). In an isolated `git archive` of that commit, with no sibling research corpus, `python3 -m unittest discover -s tests -v` ran 5 tests: 1 passed and 4 errored because the tests attempted to open private `src-orig` paths. The original workspace passed all 5 because those files were present. The old `scripts/validate.py` compared the two host logs' hashes and event counts but did not replay the altered log; its negative-control status was `OBSERVED`.

After the patch, a copy of only the repository's tracked and new publishable files, with no `src-orig` sibling, passed `python3 scripts/validate_public.py` (5/5 checks) and `python3 -m unittest discover -s tests -v` (7/7 tests). All checks used Python 3.12 standard-library code and no network, device, APK, account, or live endpoint. In the owner workspace, `python3 scripts/prepare_public_evidence.py --check` matched the checked-in JSON to the research corpus, `python3 scripts/validate_private.py` passed its rerunnable checks, and `python3 -m unittest discover -s tests_private -v` passed 1/1.

## Changed material and claim boundaries

- `data/` contains the genuine fixed-build 89/66 selector-to-variant semantics, a method owner/name histogram totaling 219 calls, VM-image metadata/digests, and a claim-status map. The preparation script derives these fields from the owner-side corpus; `--check` compares every exported field with the original without rewriting it.
- `scripts/validate_public.py` and `tests/` check only publishable derived properties and malformed parser inputs. `scripts/validate_private.py`, `scripts/private_host_replay.py`, and `tests_private/` check the actual private decoder, replay, and paired Type-3 run.
- `README.md`, the reproduction report, validation matrix, replay chapter, and affected cross-references now label public, private, and historical-only results consistently. The research narrative and ISA catalog remain intact.

The strict positive replay used the paired decoded VM and original host log, exited 0, matched three results, and consumed 219/219 calls. The same VM with the modified log exited 3. The negative CLI did not emit a JSON report. Instrumenting the same strict replay adapter identified the first mismatch at **event sequence 160**, which is **host index 155 (zero-based), the 156th host call**. Method shape, PC, and target matched; encoded arguments differed. The CLI's sanitized mismatch location and kind agreed. No raw URL or argument value was published. The 21-record Type-3 content result and 11,241-byte layout-preserving MRR rebuild were privately reproduced; they do not establish independent full-request generation.

The 8,187-event instruction result, eleven-image matrix, and independent 11,833-byte MRR result remain `RECORDED_NOT_RERUN`. Public aggregates cannot independently verify the private 219-call execution or 21-record ciphertext equality. Server acceptance, Play Integrity equivalence, production token generation, and a Google vulnerability remain unclaimed.

## Publication review

The new evidence retains selector/semantic mappings, aggregate method counts, header fields, lengths, and hashes. It excludes bytecode and decoded images, log event order, host arguments, object identifiers, URLs, request/response bodies, device identifiers, and record ciphertexts. The repository has one reachable historical commit; its tracked tree contains no `src-orig` or `private` files and no `.bin`, `.log`, `.zip`, or `.apk` captures. The new files were reviewed for credential, token, URL, session, and object-identifier material. `src-orig` remained read-only and outside Git. No network request, push, release, or visibility change occurred.

**Recommendation: GO for review of this local patch before publication.** The current public repository remains at its prior commit until the owner commits or publishes these changes. The remaining limitation is that external readers can verify only the derived public evidence; owner-side captures are required to rerun execution claims.
