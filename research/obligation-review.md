# Review obligations for the third inspection package

The [independent exposure check](scope-review.md) reconstructed all
584 obligations and their prerequisite sets. The [change assessment](amendment-review.md)
examined all 22 earlier reviews touched by the revised evidence uses.
Both cover the specified development inputs only.

## Reproduce

Use the [package build environment](scoped-package.md). Supply new paths
for the two archives and an external review report. Discard partial
outputs if the process fails. The builder uses one current eligibility
assessment for both construction and reconciliation.

```sh
python -B -m research.scoped_package ../sces ../third.zip ../second.zip ../rows.json
```

The SHA-256 of rows.json is
`e963c4ff53fc4e725c4ef73778d5146348300558d6f57e4bd53383b0dcf143ba`.
The CI workflow checks this digest and compares two builds. For the
historical independent run, place a copy of [the checker](scope-review.py)
beside measurement-index and the original paired-3efb23b evidence directory.
The checker requires the exact private local log digest. Repeat builds
with other clocks and paths can reproduce the review report without
reproducing that historical log.

## Reading a row

Look up an obligation by its ledger ID in rows. The original review
and basis remain historical. Each scope is a SHA-256 over the canonical
Engine encoding of an object containing slot (the ledger ID) and inputs
(the complete row without scope). The premises map binds direct parents
to these new scope digests, recursively. A reference binds the adverse
branches of every operation it requires. A branch uses the enclosing
operation's data through its parent. The additional conflict cases belong
to their operations. Fourteen separate conflict supplements retain
their own digests.

Use the same report's archive, historical impact and resolution digests
with the row scope. The body digest addresses the actual embedded record.
The scoped basis on its own cannot prove review of a changed parent.
For example, follow I to 08 using premises and check the revised findings
and exclusions for both. The amendments object binds the 22 conditional
findings to those exact scopes. These are development review inputs.
All new scientific decision fields remain null.

## Carrying decisions forward

For candidate 3, the [change assessment](amendment-review.md) supersedes
the historical search/power retention of sensitivity-units. Unavailable
reinspection leaves that claim outside this successor. The cluster summary
remains discovery-only. Neither direct lead supports this row. Retain only
the assignment, repetition and dependence challenge through 08, I and S.
Keep inference-perturb excluded from search/prior. Across the 22 affected
rows, 87 original link occurrences have matching scoped sources and uses,
nine are superseded and five excluded. No assignment creates a new
scientific premise. The two amended texts and their dependent reviews
still require the publication procedure.

For use counts, identify occurrences by claim path and original index.
A regular control's use appears at both operation and branch. Count it
once. Of the original 2,394 uses, 35 are withheld and 2,359 retained,
including 20 with narrower scope. The opening exclusion on op/rule
has no branch. Follow each control's receipt and body for its exact
reason, authority and limitations. Forty-one controls have no retained
evidence role, including six supported examples. A passing behavior
check alone cannot support an empirical or mathematical claim.

The affected lists overlap. They include 115 rows exposed to the
independent holdout and 218 exposed to use changes, with seven in common.
The diagnostic list includes 30 branches and three references. Preserve
both predicted and observed locations and adjudicate the separate
[location convention](../docs/scalar-diagnostics.md). Retain the d6
[duration disagreement](reference-assessment.md) and distinguish
false alignment from missing alignment. The 228 rows outside these
screens still require checks of currency, method, implementation,
evidence and authority. No screen grants a waiver.

Keep the 500 open entries in the original investigation ledger separate
from the 84 historical reviews. Subject 21 and the two pending searches
require the independent sealed challenge. Its 16 dependent operations
and 96 branches remain exposed. No pre-seal experiment can replace it.
