# Local differential validation

The [combined inventory](validation-matrix.md) reconciles 134 steps
and distinguishes complete comparisons from intentional faults and stops.

See the [isolated comparison trials](shadow-trials.md) for the frozen
preselection cases, replay commands and limits of the retained evidence.
The [warm and history experiments](shadow-paths.md) add seeded rejections,
a stale graph control and consecutive changes of the trusted base.
The [integrated comparison](integrated-shadow.md) follows both paths
through the offline archives, inspection reports and consumer replay.
The [pinned active selection](../research/selection_checks/README.md)
and [synthetic transitions](../research/selection_checks/transitions.md)
extend the experiment to active evidence. Only the explicit selection
entry point accepts a pinned publication file.

## Investigation read inventory

Run the [independent read-set check](../research/read-audit.md) in a
clean checkout. Use a disposable CPython process for the audit hook.
The first command needs only this revision and the standard library.
The second also needs the external cold observation described in the
[integrated comparison](integrated-shadow.md) beside this checkout.
Keep outputs outside the observed tree.

```sh
python -B -S -m research.read_closure > ../read-closure.json
python -B -S research/read-audit.py
```

The revised observer delegates dictionary access to the original maps.
The operator replayed the independent checker after this correction.
Every subject retained the earlier file and query inventory, including
repeated accesses to the same empty conflict list. The pinned subject
digest in the tests excludes the checkout manifest, which changes when
documentation or tests change. Each observation still checks the complete
manifest before and after tracing and reconstructs the shared input digest.

The regression suite checks an attempted open that fails, unexpected
reads and omitted lookups. It also adds and removes a conflict and an
indirect disposition in a temporary synthetic graph and verifies rejection
after removing the sole dependency. Separate membership tests require
invalidation in both directions for all 37 subjects. These controls
exercise the collector and invalidation graph independently. They cannot
replace end-to-end rejection tests on governed records.

## Registry comparison

This development experiment covers the preselection registry. It has no authority to approve a candidate, change a disposition, replace a required check or write a publication. Keep running the [complete validation procedure](governance.md). Use an isolated project environment with the pinned SCES dependencies and a quiescent worktree. From the repository root supply the full trusted base commit, for example in PowerShell

```powershell
python -B -m research.shadow ../sces (git rev-parse main) > ../local-comparison.jsonl
```

The two JSON lines are cold and warm observations. Store them outside the repository with the candidate revision, invocation and environment. They contain local paths. Each observation runs a clean SCES registry, history and publication validation, eligibility on a separate fresh registry, and the complete research coverage report. It then repeats those steps with a separately loaded instance of the pinned policy using the same assessment instant. Every new observation obtains a new instant. A comparison can reject or find a discrepancy. Only the official checks decide acceptance.

## Check inventory

| Family | Required inputs and products | Local treatment |
| --- | --- | --- |
| Discovery, path safety and decoding | Exact record membership, directory and filename, file bytes, decoded values, duplicate and revision checks | Always rediscover and decode. Additions, deletions and moves affect membership and the whole registry. |
| Individual record schema | SCES policy, record kind, path and bytes, validator, interpreter and dependency versions, base and local reader | Retain a successful schema check for unchanged bytes in the same context. |
| History | Trusted tree, previous selection, records, artifacts, releases and advisories | Always compare every historical file. Shadow reads bounded regular blobs in one batch. No history result is cached. |
| Integrity and evidence | Claims, references, aliases, inverse relations, dependencies, source rights, receipts, conflicts, qualification, generated fields, clocks and withdrawals | Full pinned policy on each path. Compare recorded identities, relationships, reviews, dispositions, eligibility and digests. |
| Research | Charter and independent inventory, operations, searches, references, all link rows and claims | Rebuild the entire ledger and compare the canonical coverage bytes. |
| Scoped investigation snapshots | Declared files, question, incoming assignments, parents, policy and complete evidence namespace | Compare the clean snapshot body against rebuilt and restored bodies, including file, artifact and record pins. |
| Scoped review decisions | Current eligibility, editions, snapshot pins, ordered parent decisions, assignment tables, attachments and query counts | Always recheck and compare the complete resulting ledger. |
| Active selection | Explicit digest, adoption, current and previous selection, source provenance, selected identities, generated claims and report, advisories and live assessment time | Default preselection command refuses a selection. With a pin, always rerun publication validation and compare successful builds with actual files. A different pin changes the entire reuse context. |
| Domain tests, schemas and examples, independent reviews, external authority, operational decisions and reproducible builds | All code, dependencies, external inputs, review context, artifacts and relevant decisions | Outside this optimization. Run in full. |

The schema decision only depends on the individual record, its schema and execution context. A changed source can invalidate a dependent claim even if the claim remains well formed. Dependency, freshness and eligibility checks always run again. Never infer a semantic decision from a retained structural pass.

## Controls and limits

The graph propagates changes in the union of the previous and current dependencies. It includes negative membership via the whole discovered record set. A baseline is usable only within the same trusted process after a successful paired evaluation. It retains exact bytes. Every hit requires equality of the bytes actually read by the validator. The input inventory, machine and reader context and individual witnesses accompany each result. No external cache is imported. Aborting an evaluation consumes the old baseline. An unrecognized policy stops loading. Unsupported tree shapes, malformed batch framing and large batches revert to the original history check. A warm positive control requires both a batch and actual schema hits.

Compare canonical results including failures, ordered schema invocations, ordered history reads and digests, previous selection, known releases, stage order and diagnostics. Timing in nanoseconds covers each evaluation, excluding common preparation, policy loading, inventory reconciliation and serialization. A path time difference is not an end-to-end saving. The experiment incurs both costs. If outcomes or inputs diverge, preserve the discrepancy, stop reuse, run the official checks from a clean state, diagnose and add a regression. Independent requalification is required before enabling any reuse for decisions.

[Regression tests](../tests/test_shadow.py) cover framing, fallback, graph changes, rejection, interruption, omitted historical reads and a stale pass. These controls do not establish full parity. Before enabling reuse, freeze and independently challenge a mutation inventory covering every dependency and invalidation class including changes in scope, clock, evidence, membership, policy, history, compound changes and recovery. Require zero divergent results and zero stale acceptances. Retain complete paired reports, witnesses, timing and independent decisions. Repeat after dependency or validation changes, at integrated research milestones, before freeze and at the release candidate. The preselection scope cannot qualify release behavior.

## Investigation snapshots

The command also compares the [decision basis](../research/decision_basis.py)
on each path. The public reconciliation function still unconditionally
constructs fresh snapshots. The experiment is restricted to a quiescent
project checkout and trusted interpreter with pinned libraries, invoked
with bytecode disabled. Restart on any code or environment change.
No external cache or serialized baseline is accepted.

Discover the whole input tree except the root Git metadata directory.
Resolve the trusted base separately through the pinned policy on each
path. Compare inventories before and after. Reject ambiguous redirected
inputs. The manifest includes sibling names, empty directories and
untracked inputs. Write reports outside the checkout.

For each investigation, take the ordered files from DECISIONS and the
common control list. Include the complete question, incoming search and
challenge IDs with their premises, declared parent edges, expected
digest and common context. The latter binds reader, policy, base, root,
governance, link table and the whole SCES namespace. This deliberately
invalidates every investigation on a new inverse edge or disposition.
The original collector can follow arbitrary registered evidence links.

Traverse dependents over both graphs. Each reused subject records a
recursive certificate over the node and its parent certificates.
The stored snapshot must also match the independently reviewed digest
and agree with the current file, question and assignment projections.
An incomplete baseline or failed restoration forces fresh construction.
Compare snapshots in full, including the failing subject when a changed
pin stops processing. Distinguish planned invalidations from executed
checks. The result preserves the pre-review coverage separately from the
reconciled ledger. The latter cannot confer publication authority.

An unchanged warm CLI observation requires all scoped investigations
to be reused and none rebuilt. Inspect the snapshot graph, input map,
reused certificates, rebuilt list and invalidation list. Failures
consume prior state. No duplicate query, expired premise, selection or
changed assignment may be excused by a snapshot hit. The stage tests
use synthetic eligibility to isolate these transitions. The paired
CLI obtains real registry decisions at a common instant.

[Investigation regressions](../tests/test_shadow_graph.py) include
independently predicted propagation for four changes and a legal
unrelated edit. They also exercise partial reconstruction, an omitted
edge and interruption. The broader mutation matrix, separate review
and release gates remain mandatory. No speedup is authorized for
protected checks.
