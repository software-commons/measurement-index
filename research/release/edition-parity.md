# Full and incremental validation across both cutoffs

The original [differential checks](../../docs/validation-matrix.md)
predate the final structural claim. At the retained local first-edition
selection the old check stopped with unmapped claim revision during
coverage. The failed cold log has SHA-256
30c90af025cf25f07606f4d59e7110c05b0cc1de4049fecc89339095b90fb304.
No warm phase ran. The failure remains a regression case.

## Procedure

From the independently verified unselected checkout S use the detached
candidate C with its original evaluation, both trees read-only to the
assessment, the pinned policy and a new external workspace. Perform
[selection verification](selected-verification.md) first. Supply the
SHA-256 of the publication file from the verified selection, separately
from the report digest. Run with the pinned reader installed.

```sh
python -B -m research.release.registry_epochs "$SCES" "$VIEW"
python -B -m research.edition_parity "$C_ROOT" "$SCES" "$S" "$SELECTION" "$VIEW" "$LOGS"
```

The [driver](../edition_parity.py) reconciles the whole view to the
selected inventory and the three immutable registry pins. It restores
the original test paths from byte-checked copies. It verifies both
inventory digests again after each pair. Any unaccounted file, missing
record or disagreement stops comparison. A changed selected tree
invalidates the investigation reuse context, even when the older view
is unchanged.

Use C for the entire SCES registry, trusted-base history, publication,
eligibility and edition checks. Require the later structural claim in
both publication builds and the eligible set. Use the verified historical
view only for the original discovery ledger and its investigation
snapshots. A later description of the implementation cannot become a
scientific premise by appearing in a later registry.

Each phase runs the full path first and compares a separate trial against
it at the same assessment instant. Keep all cold and warm logs and exit
status outside the repository. Compare results, calls, witnesses, selected
outputs, context and history. Only the assessment instant is removed
from the result when comparing phases. Retain both times. A mismatch
or interrupted run requires a fresh full baseline and investigation.
The workflow repeats the pair for selected events. Its temporary files
cannot supply durable release evidence. Preserve independently executed
pairs against the actual candidate with the full external audit records.

## Local observation

The [independent reconstruction](dual-period-check.md) covers the original
[offline rehearsal](offline-candidate.md) with source
023d239b172d4e75501a1078b4f13e6278dc2f76, candidate
bc2ff1953ca9009f0e4de8c8f156329b9780303c and publication digest
5c2ad9aae1e8e96cb2695984ea5102883cf13762187be441ab52d8ea5ede83bb.
A separate verifier checkout of S used the revised edition_parity.py,
selection_parity.py and shadow.py. Neither the source used for VIEW nor
the candidate was patched. The disconnected worker and input manifest
digests were 61a6c9defaa6d9835861e554c33aeb335fc5b0e39bd65c7346a0e5fc3ca7d256
and 242fb3cf90733e4c228d2dcb8454ea9d4dfaa88bf063fa58c7ea48fe1bedb302.

| Phase | Full seconds | Trial seconds | Schema witnesses | Reused investigations |
| --- | ---: | ---: | ---: | ---: |
| Cold | 36.30 | 28.11 | 0 | 0 |
| Warm | 35.21 | 23.81 | 1,342 | 37 |

The pinned policy checked 1,450 history entries. Each lane made 2,684
record schema calls across two registry passes. The full and trial
results agreed in both phases. The cold and warm log digests were
801a40f22eaebe8152d02874c526693f30cc3d593861a52687355486557f41f9
and 178956d671c703948651eae05f7f36292b2711417bd0c70fd0efa0a5d253dcd0.
The timings exclude preparation and external verification. History
batching also affects cold timings. This single comparison cannot
establish a general speedup. Keep full checks and independent build,
operational, scientific and release review for every actual selection.
