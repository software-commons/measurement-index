# Warm invalidation and history qualification

These experiments extend the [first 43 trials](shadow-trials.md).
Use the same pinned policy, independent clean checkouts, local raw log
precautions and preselection limitations. Neither test changes a shared
validator. Each invocation creates and removes only its own temporary
fixture. Run one at a time. Preserve stderr and exit status separately.

## Rejection from a clean seed

In a clean checkout at `a0dd12f1f84a37175e9d2fad08fdffb5575c4c72` run

```powershell
python -B -u -m research.warm_trials ../sces > ../warm.jsonl 2> ../warm.log
```

From a separate audit checkout run

```powershell
python -B -m research.trial_audit ../warm.jsonl a0dd12f1f84a37175e9d2fad08fdffb5575c4c72 --warm > ../warm-audit.json
```

The [manifest](../research/warm-trials.psv) fixes one verified cold
baseline. Every later row receives a separate deep copy of that in-memory
session. The preceding file list governs cleanup only. Check every reused
schema against the exact unchanged subset of the records reached before
termination. Check every restored snapshot against the seed, its input
bindings, its recursive witness and the freshly computed result.

An independent reviewer predicted rejection stages and hit counts before
reading outputs. Moving a record should allow only 126 schema hits and
removing a required field only 30. For scope, denominator, link and review
changes the predictions are 28, 1, 0 and 37 investigation hits respectively.
Review and discovery checks must still reject after all 37 hits. The two
rows changing both target and denominator produce identical writes because
the fixture sorts paths. Count them as repeated observations of one change.
Investigation 06 should reject before 02.

The final fault substitutes the baseline target digest inside the alternate
dependency graph only. The actual file, the full run and both evaluation
outputs are untouched. A detected stale success requires a real failure at
02, all 37 stale-path witnesses, the seed result at the new clock, session
disablement and loss of both baselines. Here only the snapshot for 02 and
its dependents are at risk from the hidden edit. This checks the value of
keeping a separate full computation. It grants no permission to trust an
incomplete graph in isolation.

The [38-case audit](../research/warm-trials-a0dd12f.json) binds a
121,673,532-byte local stream having SHA-256
`482edc899a634df009ecb5cbf9733cf87c67ecf20df4b0cf5aa871a7f42705c4`.
Independent streaming review reproduced all predictions. Five passes
and 28 rejections agreed byte for byte. Four guards stopped before
comparison. The hidden edit caused exactly the predicted divergence.
The first auditor draft expected a colon after the diagnostic. The
corrected audit requires the exact exception type and message and
checks the subject separately in the ordered trace. No new trial was
substituted. Guard state and disablement depend on harness assertions.
The early interruption guard has an empty report.

## Consecutive comparisons

At `494714a3e37a4a8537279f7f53c6d01cbbab4f86` run

```powershell
python -B -u -m research.path_trials ../sces > ../paths.jsonl 2> ../paths.log
```

From the audit checkout run

```powershell
python -B -m research.path_audit ../paths.jsonl 494714a3e37a4a8537279f7f53c6d01cbbab4f86 > ../paths-audit.json
```

The [sequence](../research/path-trials.psv) uses one session throughout.
It assesses each intermediate state on two paths from the same tree to the
same pair of unrelated edits. Each call compares both paths at the same
instant. For convergence across calls only, first verify exact agreement
within each pair and then remove the varying assessment timestamp. Keep
all decisions, including any effect of time on them.

Two synthetic unreferenced Git objects in the disposable clone use real
project trees with 23 and 52 protected files. Each has the same early
parent. Neither descends from the normal trusted base or from the other.
Check merge bases before execution. A new base must invalidate all hits,
even for identical trees. This tests the effect of an explicitly supplied
base on validation. Establishing the authority of a base belongs to the
caller. These objects cannot serve as published history.

Finally interrupt after both evaluators return but before reconciliation.
Keep both outputs and require the injected exception, precise rejection
and cleared state. The interrupted record carries the prescribed inputs
and context by reconstruction from the preceding call and mutation.
It lacks the final session inventory recheck. It cannot certify a complete
comparison. The following two calls must recover cold and then warm.

The [13-step audit](../research/path-trials-494714a.json) binds a
94,910,348-byte local stream having SHA-256
`b8e7f52a516c9b868f4de109e8440572ce4dac4119c0ce1c3dfa3dbd6dc7a3cd`.
Independent streaming review reconstructed both synthetic commit IDs,
checked every historical file against the source trees and verified
all 12 completed comparisons. Both edit paths converged. Each change
of base cleared both kinds of reuse. At interruption the paths agreed
on rejection at 02 with 1,222 schema hits and four investigation hits
on the alternate path. Recovery recorded zero hits, then 1,222 and 37
respectively. This tests a caught exception in one process. It cannot
establish crash recovery, publication parity or independent review of
the complete dependency inventory and exact release builds.
