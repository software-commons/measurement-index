# Development validation inventory

The [independent review](../research/selection_checks/case-decision.md)
accepts these bounded development observations. The
[initial review](../research/selection_checks/case-review.md) records
the gaps that led to the additional controls.

The [case map](../research/selection_checks/case-map.json) has SHA-256
`d94ddd20b9c9d7d36faa9432fb65ab48a8b88db65ea4b93508d45bcac1c3121b`.
It binds the [check inventory](validation-shadow.md) to 134 named steps.
There are **117 completed comparisons** with identical full and trial
results, comprising 59 acceptances and 58 rejections. Four intentional
differences were detected. Thirteen other steps stopped at a guard or
interruption. None of these seventeen steps counts as an agreeing pair.

## Finite scope

| Group | Steps | Scope and evidence |
|---|---:|---|
| shadow | 43 | [Initial ordered trials](shadow-trials.md) at b5ae156. Includes stale success, omission and disablement. |
| warm | 38 | [Seeded mutations](shadow-paths.md) at a0dd12f. Fresh copy of the successful baseline for each change, including blind removal of an actual dependency. |
| path | 13 | [Consecutive paths](shadow-paths.md) at 494714a. Reversed order, baseline restoration, sibling history, interruption and recovery. |
| integrated | 2 | [Preselection observation](../research/equivalence-observation.md) at 3efb23b. Eleven outputs per lane, cold and warm. |
| selected | 2 | [Active rehearsal](../research/selection_checks/README.md) on b71d3d5 with the separately identified driver. Thirteen outputs including the eleven inspection outputs. |
| adverse | 3 | Same rehearsal inputs with the charter history base. Cold refusal of withdrawal, changed claims and missing claims in sequence. |
| transition | 19 | [Synthetic transitions](../research/selection_checks/transitions.md) with an advised predecessor and no previous active pointer. Seven warm refusals and cold recoveries. |
| predecessor | 7 | [Active base](../research/selection_checks/predecessor.py) with the same pinned synthetic SCES fixture. Original, warm, rewrite, recovery, missing predecessor, linked successor and warm successor. |
| supplement | 7 | [Additional controls](../research/selection_checks/supplement.py) on 3f2fa5d. Target plus unrelated edit, restoration, late declaration fault, disabled retry and fresh cold and warm runs. |

Group and name together identify a step. The map preserves each raw
record digest and the prior audit identities. For a completed pair it
also records the final stage, semantic digest, schema and snapshot hit
counts, digest of the two witness maps and both evaluation times in
nanoseconds. Use the local logs for exact inputs, context, diffs,
diagnostics and dependencies. Keep local paths out of the public index.
The driver map describes the reconciliation checkout. Use each earlier
observation's own revision and context for historical execution.
In particular the earlier schema counts cannot establish per-call
evidence added later.

## Change classes and limits

* The shadow and warm manifests cover path membership, addition with
  alias collision, deletion, relocation, malformed record, new incoming
  edge, unresolved cross-reference, cycle, changed record and history.
  The global scans, decoding, dependency and negative membership checks
  run on each path. The corresponding compound cases add an unrelated edit.
* The research cases change questions and scope, denominator, reverse
  links, assignments and discovery queries. Both original target plus
  denominator orders stopped at 06. The supplemental target plus unrelated
  edit reaches 02 with four snapshot hits. A later injected duplicate
  declaration causes a live read mismatch after those four hits. The
  trial rejects while the reference succeeds. Reuse then stops. Only
  the new session's full clean result may seed the subsequent warm pass.
* Time advances with unchanged evidence and in compound edits. Source
  invalidation reaches the selected claim through its dependency.
  Release withdrawal, loss or modification of generated claims and
  historical advisory changes all reject while structural hits remain.
  A different valid pin itself invalidates reuse. Rewriting the same
  release under an active base and omitting the required predecessor
  fail at publication validation. Only a properly linked successor passes.
* Base, policy and reader changes include compounded edits. No disk
  cache exists. Moving a cache between environments is outside this
  model. Interpreter and dependency identities participate in context.
  Removed, corrupt and incomplete entries, omitted edges and interrupted
  evaluations either cause fresh construction or disable the session.
  The history batch still reads every required object. A fallback
  cannot supply a successful warm demonstration.
* Schema and snapshot witnesses are the only reused results.
  Eligibility, advisory state, rights, downstream references, rules,
  formulas, examples, protected checks, scientific decisions and
  products have no cached acceptance branch. They require their own
  complete checks. No claim about a changed domain algorithm follows
  from a schema hit or an injected fault. The small synthetic case
  isolates registry transitions and does not test research reuse.
  An earlier rejection supplies no evidence for a later stage.

## Replay and maintenance

Keep the original external evidence directories beside this checkout.
Use the case map revision, pinned project environment and byte-preserving
redirection. The original map uses CRLF. Preserve these bytes across
checkouts. On LF hosts convert only the new output to CRLF before
comparing the observation digest. The script verifies the three retained streams and their
compact audit bindings, compares the integrated products, checks the
selected logs and replay products, reruns the transition oracle and
indexes the remaining local logs. Require the exact map digest above.
Use the separate auditors in the table for the original semantics.

```sh
python -B -m research.selection_checks.matrix .. > ../rechecked.json
```

For new observations use fresh external directories. The predecessor
test runs in the project workflow. To reproduce the supplement, copy
the driver **outside** a separate clean 3f2fa5d checkout, set PYTHONPATH
to that checkout, and run the external script from there. It creates
a disposable clone. Use the project Python with the pinned dependencies.

```sh
python -B -m research.selection_checks.predecessor ../sces ../fresh-base
# From the clean historical checkout with its root on PYTHONPATH
python -B ../supplement.py ../sces ../fresh-supplement
```

The retained directories are mi-predecessor-1 and mi-parity-supp-1.
Keep the logs from reruns separate. Assessment clocks, temporary paths
and timings vary. Use the historical map for this observation only.
For example the full and trial selected registry lanes took about
789 and 580 seconds warm, but 407 and 544 seconds cold. Evaluation
times exclude preparation, independent replay and the compulsory
reference run. No net speedup or permission to skip checks follows.

A mismatch disables reuse. Preserve the failing evidence, invalidate
affected baselines, repeat from a fresh full evaluation and add a
regression before independent requalification. Repeat comparison after
relevant dependency or validator changes, at integration milestones,
before freeze and against the exact protected candidate. Retain active
edition checks and independent build and publication controls throughout.
