# Active registry transitions

The [synthetic transition test](transitions.py) uses the pinned SCES
test fixture in a temporary repository. It runs in a separate process.
The six records are one claim, a dependency and its source, two
verifications and a disposition. These synthetic assertions supply no
scientific evidence. Do not insert them into the governed index.

Use a local Git identity environment without author or committer
overrides, the pinned SCES checkout including its tests, and an absent
log directory outside this repository.

```sh
python -B -m research.selection_checks.transitions ../sces ../transitions
python -I -B research/selection_checks/transition_oracle.py ../transitions
```

The fixture and validator must match their reviewed digests before
execution. The fixture freezes a synthetic source, builds release v1,
commits it and commits an advised withdrawal. The latter commit is
the history base. Both paths read its six records, three artifacts,
claims, report and advisory. On failure require the correct read
prefix. For example, the advisory sorts first so rewriting it fails
on the first comparison.

For each pair use one explicit test clock instant, synthetic mode,
the fixture's repository identity and an empty research coverage
map. The synthetic registry has no Measurement research ledger.
Registry validation, publication builds, history and eligibility use
the pinned SCES implementation. No patches apply to the production
entry point. The [218-claim observation](README.md) covers the actual
index, domain ledger, investigation snapshots and downstream outputs.
Here the small fixture isolates changes of publication state while the
same process holds an accepted schema baseline. It exercises no
investigation reuse and cannot qualify a real edition.

## Expected sequence

| Step | Change | Required outcome |
|---|---|---|
| seed, warm | Active v2 points to v1 report | Pass with zero, then six reused paths |
| withdraw | Add v2 advisory | withdrawn-release |
| alter | Append a space to claims | artifact-digest |
| omit | Move claims outside release | incomplete-release |
| history | Append a space to the old advisory | history-rewrite |
| dependency | Invalidate the supporting source by new disposition | inactive-evidence at that source |
| due | Advance to the exact source deadline | Pass with six reused paths |
| expired-source | Advance one second | stale-evidence at that source |
| expired-claim | Advance past both deadlines | stale-claim before evidence traversal |
| repin, repin-warm | Replace the uncommitted v2 candidate with valid v3 and change the pin directly | Pass with zero, then six reused paths |

Each of the seven rejections must still exercise six schema hits.
It must stop before successful publication output or any downstream
decision and leave no usable baseline. Restore the fixture after each
rejection and require a cold pass before the next step. Clock recovery
resets simulated time for testing only. No live expiry can be reversed
this way. Repinning changes the context without relying on a preceding
failure to evict the cache. Nineteen comparisons are required.

## Observation

On 2026-12-29 UTC both commands passed with the external directory
mi-transition-2. The [independently written checker](transition_oracle.py)
verified all nineteen comparisons against the pinned synthetic origin,
including all seven warm rejections, the seven immediately following
cold recoveries and the direct v3 switch. It checks each reached record
call, schema hit, stage and historical read, as well as the exact errors
and both generated receipts on success. The [result](transition-results.json)
binds each complete paired log. Repeated executions have different
temporary paths and durations. Compare outcomes and checked inputs
rather than expecting identical log digests across executions.
