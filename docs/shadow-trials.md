# Preselection comparison trials

The [43-case manifest](../research/shadow-trials.psv) was fixed at
`b5ae156aa5fe3e474368c543205b2273997b028e` before execution. Its raw
SHA-256 is `806c9eed085ac5f64b68528ead9c064bb8647baff4d4df5d9d5dbec1008cc5d5`.
These checks extend the [paired validation experiment](validation-shadow.md).
They confer no authority to skip protected checks, select facts or publish.

## Reproduce

Use two clean project checkouts with full history and the pinned Python
environment. Keep the first at the trial commit above and the other at
the revision containing this audit. Place the pinned SCES checkout beside
them. Work only on trusted project inputs. The runner makes a new disposable
local Git clone, without hard links, beneath the first checkout's parent.
It never sends changes to a remote. Reserve space for the clone and paired
outputs. Keep raw reports local because they include machine paths.

From the trial checkout, with stdout redirected as bytes outside both trees,
run the following command. Save stderr separately with the invocation and
exit status. Only a successful complete run is eligible for review.

```powershell
python -B -u -m research.shadow_trials ../sces > ../paired.jsonl 2> ../paired.log
```

From the audit checkout run

```powershell
python -B -m research.trial_audit ../paired.jsonl b5ae156aa5fe3e474368c543205b2273997b028e > ../audit.json
```

Preserve the original observation and its digests. New runs have new times
and paths. A later candidate needs its own execution and impact review.
The audit rejects a different manifest and drift of shared trial inputs.
A legitimate method change may require a successor experiment.

## Reading the trials

Each row describes the complete edit set relative to the clean tree.
The fixture reverses the previous edits before applying those for the next
row. This permits actual recovery and reversal across calls to one Session.
The two Git bases are earlier project commits. The usual short history
contains 23 protected files. An earlier one has none. Changing the trusted
base invalidates reuse. This exercises different history lengths and a
historical rewrite. It does not simulate two competing published releases.

The runner first checks both cold and warm paths. It then exercises
changed subject inputs, a duplicate identity, removal of a premise
disposition, a moved record, a new edge, a cycle, a dangling target,
a changed claim digest, changed protected history and a malformed record.
Further cases change the scope, denominator text, independent review,
inverse assignment and discovery inventory. The rejection after a
denominator edit concerns the pinned method document. Numerical
denominator correctness needs separate measurement tests.

Clock expiry uses a process-local substitution for one observation.
No host clock changes. Other cases change the history base, corrupt or
remove a saved output, omit an input edge, interrupt a run, or challenge
policy, reader and selection guards. A divergence disables the session.
The harness tests the disabled state before creating a fresh session.
The two deliberate result faults alter the alternate output after
evaluation. They test the alarm for a false success or missing snapshot.
They do not establish that a real stale cache entry can be accepted.

## Audit boundary

The auditor reconstructs committed input bytes from a Git archive,
recomputes the requested edits, checks the manifest order, and compares
canonical results, diagnostic paths, check coverage, history, snapshot
pins and reuse certificates. It checks the same environment throughout.
The clock observation and diagnostic details remain semantic. The input
tree, root and timing are retained in local reports. The audit depends
on a trusted local execution and does not authenticate an arbitrary log.

A guard stop before evaluation has no paired outputs. Interrupted execution
is recorded by the harness as an exception category. The frozen harness
does not distinguish another interruption of the same class. Only ordinary
comparisons and the injected mismatch records retain both results.
Most negative edits follow a rejection and thus run cold. Fresh rejection
and successful recovery cannot substitute for a warm invalidation test.
Further qualification requires warm and compound variants, independently
checked fault provenance, full-history comparisons at integrated milestones
and the independent sign-off specified in the delivery plan. Keep the full
uncached path authoritative throughout.

## Retained observation

The [compact audit](../research/shadow-trials-b5ae156.json) records
case outcomes, assessment digests and evaluation durations for the
trial commit. The raw local stream had 192,676,232 bytes and SHA-256
`c281626cf706d9de941b8cdf16ce821c2156cc739312774e0e717e95e2f529b3`.
An independent streaming check and the auditor at
`7a560abcbfef0b0ee7bbcc30be5f3f5cc0b06a4a` agreed on all 43 cases.
All 34 ordinary pairs matched, with 17 acceptances and 17 rejections.
Seven guard stops and two deliberate divergences behaved as predicted.
The reviewer verified ordered rebuilds, retained snapshots, clean
recovery and the precise injected differences. No material discrepancy
was found in those pairs.

Only related, add, expired and compound among the ordinary rejections
used schema witnesses. Only related and compound reused snapshots.
The cold and warm observations each checked 584 obligations and 211
eligible claims. The warm path witnessed 1,222 schema checks and 37
snapshots. These figures describe the measured scope only.
