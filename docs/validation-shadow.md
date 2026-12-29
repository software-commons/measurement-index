# Local differential validation

This development experiment covers the preselection registry. It has no authority to approve a candidate, change a disposition, replace a required check or write a publication. Keep running the [complete validation procedure](governance.md). Use an isolated project environment with the pinned SCES dependencies and a quiescent worktree. From the repository root supply the full trusted base commit, for example in PowerShell

```powershell
python -B -m research.shadow ../sces (git rev-parse main) > ../local-comparison.jsonl
```

The two JSON lines are cold and warm observations. Store them outside the repository with the candidate revision, invocation and environment. They contain local paths. Each observation runs a clean SCES registry, history and publication validation, eligibility on a separate fresh registry, and the complete research coverage report. It then repeats those steps with a separately loaded instance of the pinned policy using the same assessment instant. Every new observation obtains a new instant. A comparison can reject or find a discrepancy. Only the official checks decide acceptance.

## Check inventory

| Family | Required inputs and products | Local treatment |
| --- | --- | --- |
| Discovery, path safety and decoding | Exact record membership, directory and filename, file bytes, decoded values, duplicate and revision checks | Always rediscover and decode. Additions, deletions and moves affect membership and the whole registry. |
| Individual record schema | SCES policy, record kind, path and bytes, validator, interpreter and dependency versions, base and local reader | The only memoized decision is successful schema validation of one unchanged decoded record. |
| History | Trusted tree, previous selection, records, artifacts, releases and advisories | Always compare every historical file. Shadow reads bounded regular blobs in one batch. No history result is cached. |
| Integrity and evidence | Claims, references, aliases, inverse relations, dependencies, source rights, receipts, conflicts, qualification, generated fields, clocks and withdrawals | Full pinned policy on each path. Compare recorded identities, relationships, reviews, dispositions, eligibility and digests. |
| Research | Charter and independent inventory, operations, searches, references, all link rows and claims | Rebuild the entire ledger and compare the canonical coverage bytes. Review remains open until separately qualified. |
| Domain tests, schemas and examples, independent reviews, external authority, operational decisions, release selection and reproducible builds | All code, dependencies, external inputs, review context, artifacts and relevant decisions | Outside this optimization. Run in full. Active selection stops the experiment. |

The schema decision only depends on the individual record, its schema and execution context. A changed source can invalidate a dependent claim even if the claim remains well formed. Dependency, freshness and eligibility checks always run again. Never infer a semantic decision from a retained structural pass.

## Controls and limits

The graph propagates changes in the union of the previous and current dependencies. It includes negative membership via the whole discovered record set. A baseline is usable only within the same trusted process after a successful paired evaluation. It retains exact bytes. Every hit requires equality of the bytes actually read by the validator. The input inventory, machine and reader context and individual witnesses accompany each result. No external cache is imported. Aborting an evaluation consumes the old baseline. An unrecognized policy stops loading. Unsupported tree shapes, malformed batch framing and large batches revert to the original history check. A warm positive control requires both a batch and actual schema hits.

Compare canonical results including failures, ordered schema invocations, ordered history reads and digests, previous selection, known releases, stage order and diagnostics. Timing in nanoseconds covers each evaluation, excluding common preparation, policy loading, inventory reconciliation and serialization. A path time difference is not an end-to-end saving. The experiment incurs both costs. If outcomes or inputs diverge, preserve the discrepancy, stop reuse, run the official checks from a clean state, diagnose and add a regression. Independent requalification is required before enabling any reuse for decisions.

[Regression tests](../tests/test_shadow.py) cover framing, fallback, graph changes, rejection, interruption, omitted historical reads and a stale pass. These controls do not establish full parity. Before enabling reuse, freeze and independently challenge a mutation inventory covering every dependency and invalidation class including changes in scope, clock, evidence, membership, policy, history, compound changes and recovery. Require zero divergent results and zero stale acceptances. Retain complete paired reports, witnesses, timing and independent decisions. Repeat after dependency or validation changes, at integrated research milestones, before freeze and at the release candidate. The preselection scope cannot qualify release behavior.
