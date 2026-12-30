# Measurement research

See the [isolated selection and withdrawal exercise](selection-rehearsal.md)
for the local SCES history, common interpretation checks and their limits.

## Reproduce the independent operation-plan check

Build the [scoped package](scoped-package.md). From the repository root
use a byte-preserving shell and the pinned Python environment.

```sh
python -B -m research.plan_replay ../third.zip > ../plan-replay.json
```

The [harness](plan_replay.py) regenerates the synthetic owner's ZIP and
operation requirements in temporary storage. The [second reader](dependency-oracle.py)
uses only the standard library in a separate isolated Python process.
The [reviewer's notes](dependency-oracle.md) describe the original local
run. The repository copy normalizes the final line ending to LF.
Its output must still match the original SHA-256
`672d15305ad8f13a3c68255683d03285d4d5ff3434698d47d458fb0ab4f269b0`.

The paired report SHA-256 is
`e78ef2ba23fa871eeeecd1c07a0f78f6634d6a367acf2b6d0b81768a8ebd252c`.
Compare all seven cases, including missing feature identities and
undeclared operations. Test the two edits under both the original digest
and hypothetical replacement pins. The omission leaves an incomplete
closure. The additional call lacks a declaration. In the unchanged case
the host recognizes the supplied features and withholds admission.
This fixed-input check establishes agreement on these semantics only.
It supplies no blind holdout result or approval for either owner.

## Investigations

The [branch evidence decisions](branch-decisions.md) join all five
assessments. The [series assessment](series-science.md) covers 224
controls. Its SHA-256 is
`cef096057825a965737a0754c16d9191407d5560945db30766522079b5cbf8ca`.

The [candidate input manifest](candidate-inputs.md) accounts for each
claim revision and traces proposed uses to the underlying evidence.

Start with the [combined operation review](operation-reconciliation.md)
to trace every proposal back to its exact control and evidence records.
It includes a separate check of disputed inputs and the limits of each
reader's response.

The [diagnostic decision](diagnostic-review.md) explains the 30
class-only matches and identifies both locations for each affected input.

Start a claim's independent execution only after its research run
finishes. Parallel reviews may address other completed research.
Call `research.pair_preflight.require_separate_runs(research, review)` before
assembling a pair. This catches overlapping intervals and reused
identifiers early. The pinned SCES validator still governs eligibility.

Each derived method includes a [premise annex](method-premises.psv).
Read it together with the exact method revision. It binds the original
method, derived claim, dependency edge and premise revision by path
and raw SHA-256. The annex preserves reviewed method bytes, including
older methods that named premises without printing their digests.
It also includes historical edges. Inclusion confers no eligibility.
Run `python -B -m research.method_pins` to reconstruct the table and
`python -B -m unittest tests.test_method_pins` to check it. Review
differences against original records before accepting any new digest.

The [reference replay](reference-replay.md) compares 38 independent
predictions with synthetic calculations across the seven candidates.

Trace [scientific dependencies](impact.md) from each reference or
operation to its research decisions and outstanding prerequisites.

The [common operation dossiers](common-dossiers.md) trace proposed
consequences through the evidence registry and retained replay. The
[independent review](common-dossier-review.md) checked the source blob,
all 49 controls and the proposed roles. It records open questions about
shared fixture evidence and expression semantics.
The [separate evidence controls](separate-evidence.md) isolate individual
withdrawals and test the limits of cached approval.

The [offline access review](access-review.md) records the input substitution
finding and independent retest of the corrected replay.

The [scalar dossiers](scalar-dossiers.md) distinguish numerical results,
the limits of recoding and separate host responsibilities.
The [independent scalar review](scalar-dossier-review.md) records
recalculated traces and the exact limits of that assessment.
The [operation briefs](operation-briefs.md) reconcile development controls
with the open ledger. The [sample dossiers](sample-dossiers.md) connect
eight operations to an independent trace reconstruction and proposed
scientific evidence. See the [scope review](sample-dossier-review.md).
See the [independent quantity replay and mutation retest](quantity-controls-review.md).
The [membership review](membership-review.md) independently enumerates pending
memberships and records the retest of typed counts and withheld responses.
The [history review](history-review.md) covers ancestry, interval and change
cases and checks that the shared answer reader preserved earlier reports.
The [ordering review](order-review.md) checks range, guards and trade-offs,
then retests schema dependencies and inspection traces across three series.
The [mapping review](mapping-review.md) reconstructs the label requests
and retests changes to synthetic decisions across twelve operations.
The [bounds review](bounds-review.md) checks the full scalar budget,
intermediate magnitudes and independently reconstructed operand digests.

Start with [MI-1](charter.md), the [scope boundary](boundary.md) and [independent discovery](reconciliation.md). The ledger defines the initial obligations. A vocabulary definition can inform multiple decisions. It cannot independently qualify one of them.

The [independent scope decision](scope-disposition.md) fixes the initial
investigation at 584 obligations and 944 links. The reviewer reconstructed
membership and adjacency separately at the stated commit. The eight
reviewed repository inputs and the disposition itself are pinned in
[the scope check](../tests/inspection/test_question.py). The ninth digest identifies
the external planning input. Keep that input with the project records.
Preserve this baseline when amending scope. Record the change, its effect
on the denominator and dependent work, and an independent decision on the
new bytes before updating the check.

After registry validation, run `python -B -m research.question 01` on a
fixed checkout to prepare the principal's review of one subject. Substitute
any investigation identifier. The output separates prerequisite subjects,
assigned searches and independent challenges from direct downstream uses.
It includes all mapped revisions for the questions and associated searches,
including failed claims, with hashes of dependency records and inspection
artifacts. A shared search may surface leads for other subjects. Check each
for relevance. Compare the dossier with the full discovery logs, cited
methods, test artifacts and current eligibility report before adjudicating.
The hashes identify inputs, without proving review or discovery completeness.
The downstream list covers direct ledger edges only. Use the full graph
for change impact. Withhold this dossier from blind reviewers until they
have recorded their own assessments.

Run `python -B -m research.coverage` after the official registry validation to attach [claim links](claim-links.psv) to the ledger. Each link records a proposed use, the current claim byte digest and the recorded evidence and verification states. Retain adverse findings and older revisions. The report does not decide eligibility, validate source authority, or close an investigation. An unsupported reading remains visible as a lead for correction.

The [scalar operation review](scalar-review.md) includes bounded derivations, counterexamples and independently calculated development controls.

The [common operation review](common-review.md) links 49 development controls to independently reconstructed expectations and scoped evidence.

**Citation correction.** In the [preserved independent replay](common-reexecution.md), read the final bullet as referring to `INTERPRETATION_1.md` lines 11 and 22 through 23. The archived note has a misencoded dash between the last two line numbers. Its original bytes remain bound to the [review inventory](dispositions.json).

## Evidence workflow

1. Record searches and actual access separately. Distinguish editions and common origin. Preserve authorized bytes or record the precise inspection route and preservation limit.
2. Store immutable source, claim and dependency revisions per SCES. Use one independently reviewable statement per claim. Preserve the precise edition, modality, conditions and exclusions. The raw claim digest covers the exact UTF-8 file including its line ending.
3. Inspect the actual invocation history. Export only the receipt fields in the pinned protocol. For a web inspection identify the Codex turn, model, call and UTC output timestamp at whole-second precision. Check the claimed text and edition. Never infer a PDF digest from extracted text. Keep private histories out of Git.
4. Use `research.packet.assemble` for direct source assessments and derivations with inspected source context. Supply a unique packet id, phase, SCES run fields excluding trace, inspected receipts, and independently authored verification decisions including claim hashes. Each source assessment identifies its capture. Each premise assessment supplies `premise_sha256` for the exact claim revision. The assembler checks the pin locally and retains the SCES dependency reference without inventing an acquisition for the claim. Store the premise digest in the method as well. Supply the independent reproduction artifact before assembling the review. Inspect the returned bytes and use `write_new` to stage new files. Only the pinned validator and subsequent selection checks can establish active premise eligibility.
5. Close and record the research execution before starting its independent review. Parallel review can proceed on previously closed batches. Assign a fresh reviewer only the claim, cited targets and relevant scope. Require a new inspection, challenge and assessment before disclosing the prior rationale. Record both phases, including disagreements. An overlapping inspection may inform discovery but cannot qualify that claim. Adjudicate separately and retain superseded revisions. A later change requires impact review.
6. Run the [repository checks](../docs/governance.md) and `python -I -B research/check_eligibility.py ../sces`. The latter applies the pinned SCES eligibility checks to all claims with a current supported and independently reviewed disposition. A count of zero gives no evidence of readiness. It does not assess research completeness, audit private provenance, test release authorization or replace the official validator.

## Edition screen

The eligibility command separately screens all linked publication dates against the MI-1 discovery frame. The date of the cited edition is distinct from the access event, verification date and later selection lock. A year, month or day clears the date screen only if the entire period is within the frame. Use a UTC timestamp at second precision when the source supplies one. Ambiguous, malformed, undated and later dates remain visible for review. The screen follows every recorded premise and source ancestor, including context and counterevidence. Never discard contrary evidence to clear a date warning.

The command rejects a selection containing a pending or ineligible claim. A recorded publication date alone cannot establish edition identity or authorize selection. Verify the date against the exact edition and all other requirements independently. For an undated page, seek a dated authoritative edition or archival witness and separately review the affected source, dependency and claim revisions. Keep all earlier records. An amendment requires explicit review. No date is inferred from the access timestamp. The standalone check is additional to the pinned validator. Active selection remains disabled during development.

## Search log

The [challenge matrix](decisions/challenges.psv) and
[independent assessment](decisions/challenge-review.md) address all
13 MI-GAP-01 questions. The [search decisions](decisions/searches.psv)
and [independent assessment](decisions/search-review.md) resolve 34 of
36 assignments including the [rank weighting referral](decisions/aggregation-referral.md).
Keep process and governance open pending 21. Preserve the original
search records and their earlier requests for follow-up.

The decision basis command checks the subject decisions first.
[Assignment reconciliation](assignments.py) then verifies the mappings,
reviewed files, query locations and parent fingerprints. A search
can retain discovery-only leads without giving them support. Other
direct links must occur under a reviewed parent with the same bytes
and disposition. A row without direct links relies on its reviewed
parent arguments. The two review packets are pinned independently.
On change locate affected assignments and reassess them before
replacing a pin. Neither the research decisions nor these assignments
qualify any operation, branch or downstream measurement.

The [MI-1 authority correction](discovery/abstract-scope.md) restricts
four independently inspected revisions to discovery. The [independent
reassessment](decisions/abstract-scope-review.md) covers revised premises
and indirect dependencies in 01, 02, 04, 08, 10, 11 and V. Preserve the
original reviews as records of their respective commits. The edition
check also excludes transitive reliance on discovery-only revisions.
The [follow-up inspection](discovery/authority-scope.md) restricts four more
revisions, bringing the total to eight. The [second independent review](decisions/source-authority-scope-review.md)
reassesses the seven decisions above and I against the retained evidence.

The coverage view locates exact query mentions in these logs by file digest and line number. It does not infer that a search ran, that the review window was exhausted or that the leads have been resolved. Inspect the log and the linked evidence before any closure decision.

- [Vocabulary and target identity](discovery/vocabulary.md)
- [SI units and dimensions](discovery/unit.md)
- [Scale and invariance](discovery/scale.md)
- [Representation, uniqueness and empirical meaning](discovery/representation.md)
- [Measurement models and covariance](discovery/model.md)
- [Finite sample summaries](discovery/summaries.md)
- [State, lineage and comparability](discovery/lineage.md)
- [Instruments and judgment](discovery/instruments.md)
- [Experimental design](discovery/design.md)
- [Missingness, censoring and detection](discovery/limits.md)
- [Dated handbook editions](discovery/handbook.md)
- [Detectability and equivalence](discovery/sensitivity.md)
- [Composite construction and multi-objective comparison](discovery/composite.md)
- [Calibration, precision and scientific decision rules](discovery/metrology.md)
- [Sampling and independent replication](discovery/sampling.md)
- [Cost scope, allocation and clock basis](discovery/resource.md)
- [Inference assumptions and limits](discovery/inference.md)
- [Measurement process and governance](discovery/process.md)
- [Derived temperature level transformations](discovery/translation.md)
- [Obligations of the adopted common reader](discovery/authority.md)

## Reproducing the review inventory

From the repository root run `python -B -m research.review_basis` and retain
the exact stdout bytes with the checkout identity. Repeat in a clean checkout
of the same revision and compare the bytes. The [inventory](review_basis.py)
starts at **every claim revision**, including superseded and unresolved claims.
It follows all dependency roles and premises, upstream sources, conflicts,
latest dispositions and their replacement history, and referenced verifications.
Successor claims also enter as roots. Unlinked drafts are outside this traversal.

The output binds the adoption bytes, record digests and local artifact
digests, byte counts and referring record paths. It does not copy source
contents. For each reached verification the collector checks the claim pin,
any independent reproduction file and the run trace. Each recorded acquisition
must match its dependency, source locator and exactly one direct inspection
event for the same execution. The inspection log may include other claims
from that run. A remote locator alone cannot verify publisher bytes.

Treat a changed manifest as a prompt to investigate the affected records.
This development check assumes the project's JSON Lines receipt convention
and a complete checkout. It neither authenticates the inspector nor grades
the research, checks the historical registry or confers release authority.
Keep the pinned SCES checks and independent inspection.

The [operational analysis](discovery/operational.md) compares three accounts
of measurement and tests when matching durations conceal different procedures.

The [timing analysis](discovery/timing.md) distinguishes procedure
identity, equivalent clock coordinates and unresolved physical time.

## Scoped investigation review

For [question 01](decisions/01.md), follow the [citation dispositions](discovery/realization.md).
Run `python -B -m research.decision_basis ../sces` with the pinned policy
checkout after registry validation. The command reconstructs direct links,
dependency histories, method and receipt artifacts, scope controls, cited
search logs, local calculations and relevant code from one clean snapshot.
It checks the combined fingerprint and independently queries SCES eligibility
and the discovery cutoff. The unit tests use simulated eligibility to exercise
the refusal paths. Only the policy command checks actual eligibility.

A changed input requires impact assessment. Preserve previous decisions
with their commits and review material. Check for new contrary evidence
even when the fingerprint matches. A new shared search assignment or
a change to a supporting test can require renewed review. The fingerprint
cannot detect an omitted lead, authenticate an assessor, establish an
instrument's validity or confer publication authority.

**01 closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[specialist assessment](decisions/01-review.md) accepted substance and
challenge, withholding discovery pending a missing result log. The
[recovered frames](discovery/operational-frame.md) and
[review addendum](decisions/01-addendum.md) resolve that condition.
The principal confirmed the omitted IOP locator and excluded video
identifier against the original reader frames. The reviewer relied on
the principal's host times. Preserve both reports, including the gap.
The accepted finding is the bounded judgment in the reviewed proposal.
No additional scientific premise was admitted by the supplement.

The initial ledger remains an immutable list of open assignments at
baseline. Apply this disposition only to 01 after checking the decision
basis. The shared searches remain open for their other subjects. In
particular the acknowledgment of an affine bridge here cannot qualify
the conversion operator or authorize substitution of actual observations.

**02 closed for the reviewed MI-1 scope on 2026-12-29 UTC.** See the
[target decision](decisions/02.md), [discovery record](discovery/target.md),
[independent assessment](decisions/02-review.md) and [typed target](../docs/target.md).
The strict check depends on host resolution of the referenced meanings.
It supplies no authority for observation reuse. The decision reuses 01
within its reviewed limits. Retain both checks together.

Run `python -B -m research.decision_basis ../sces` for the current reconciled
view after registry validation on a clean checkout. The command checks
all recorded decisions against the same eligibility assessment, includes
only reviewed rows, and reports the remaining open count. A failed check
withholds the report. Reassess changes to a shared basis before relying
on any dependent decision. Search and challenge rows require separate
dispositions even where individual investigations use their findings.

[Logarithmic level discovery](discovery/levels.md) records the single-level
definitions, a conflicting adjacent expression and the reporting limitation.

### Replaced claims in an investigation

The investigation basis includes all direct assignments, including
the claim bytes, previous dispositions, contrary assessments and traces
for superseded revisions. When present, each supersession records the
exact old claim, its current disposition, its reason and its successor.
Review the mapping and every use before accepting a new fingerprint.
Only a directly assigned, independently reviewed and supported successor
of the same identity at a higher revision can supply current support.
The pinned registry must separately clear eligibility and edition checks.
Chained replacements, unassigned successors, unresolved disputes and
unreviewed changes require adjudication before closure. Never discard
a failed claim from the assignment table to clear this check.

The [reporting correction](discovery/levels.md) illustrates the rule.
A superseded revision stays visible and confers no authority. Questions
03 and 05 still require decisions about transformations and uses.

The [Stevens review](discovery/stevens.md) distinguishes historical
conventions from statistical permissions. The [orientation example](../docs/orientation.md)
checks signed interpretations, uncertain supports and a transformed band
without assigning preferences. These inputs inform 03, 05 and 18. Their
investigation decisions remain separate.

**15 closed for the reviewed MI-1 scope on 2026-12-29 UTC.** See
the [composite decision](decisions/15.md), [citation checks](discovery/composition.md),
[linear sensitivity example](../docs/composite.md) and
[independent review](decisions/15-review.md).

**16 closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[vector decision](decisions/16.md) and [independent review](decisions/16-review.md)
cover basis changes, shared uncertainty and partial order. The review
also considers the covariance pin check for 09, 14, B and M.

**18 closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[orientation decision](decisions/18.md), [citation record](discovery/orientation.md)
and [independent assessment](decisions/18-review.md) cover signs relative
to a reference and membership in a supplied region. No preference or
ranking follows from either result.

**03 closed for the reviewed MI-1 scope on 2026-12-29 UTC.** See
[scale decision](decisions/03.md), [lead reconciliation](discovery/scale-scope.md)
and [independent assessment](decisions/03-review.md). Four superseded
revisions remain in the evidence history. The 26 active premises do
not establish a particular instrument's validity or close question 05.

**04 closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[conversion decision](decisions/04.md), [citation pass](discovery/unit-citations.md)
and [independent assessment](decisions/04-review.md) cover conditional
dimension arithmetic and affine conversion. Actual calibration, unit
authority and qualification of the convert operation remain separate.

**11 closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[validity decision](decisions/11.md), [challenge record](discovery/validity.md)
and [independent assessment](decisions/11-review.md) separate direct
observations from interpretations. A new use requires its own evidence.

**20 closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[authority decision](decisions/20.md), [citation pass](discovery/authority-pass.md)
and [independent review](decisions/20-review.md) distinguish shared
origins from independent verification. Run
`python -B -m research.origins ../sces 20` to inspect the pairs.

**B closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[historical decision](decisions/B.md) and [independent review](decisions/B-review.md)
require [release-specific warrants](../docs/historical.md) for both sides.

**23 closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[transfer decision](decisions/23.md) and [discovery pass](discovery/transfer.md)
received a [conditional assessment](decisions/23-review.md). The
[survey citation record](discovery/sampling-citations.md) and independent
[addendum](decisions/23-addendum.md) resolve the outstanding condition.
The [reader](../docs/transfer.md) evaluates a directional argument only.

**24 closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[conditioning decision](decisions/24.md), [citation checks](discovery/conditioning.md)
and [independent review](decisions/24-review.md) cover model ambiguity
and the limits of numerical comparisons.

**25 closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[guard decision](decisions/25.md), [competing conventions](discovery/guard.md)
and [independent review](decisions/25-review.md) cover one upper rule
with an explicit uncertainty ceiling.

**M closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[paired decision](decisions/M.md) and [initial challenge](decisions/M-review.md)
led to a correction preserving unknown controls when a mate is missing.
The [independent recheck](decisions/M-addendum.md) also covers 13 and I.

**17 closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[instrument decision](decisions/17.md) and [independent review](decisions/17-review.md)
test disagreement, recoding and changes to the scoring manual.

**19 closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[missingness decision](decisions/19.md) and [independent review](decisions/19-review.md)
separate membership, available information and the inference model.

**22 closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[resolution decision](decisions/22.md) and [independent review](decisions/22-review.md)
bound elapsed time under two [floor rules](../docs/elapsed-grid.md).

**C closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[censoring decision](decisions/C.md) and [independent review](decisions/C-review.md)
use 19 and 22 together to test event bounds after interrupted follow-up.

**D closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[population decision](decisions/D.md) and [independent review](decisions/D-review.md)
trace membership across [changing denominators](../docs/population-flow.md).

**S closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[sensitivity decision](decisions/S.md) and [independent review](decisions/S-review.md)
distinguish saturation, low detection probability and justified equivalence.

**L closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[longitudinal decision](decisions/L.md) retains the [failed challenge](decisions/L-review.md)
and [independent correction review](decisions/L-fix-review.md).
Evidence identities must agree across the assessment and change inputs.

**05 closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[family derivations](decisions/05.md) and [independent review](decisions/05-review.md)
separate admissible representation changes from validity and execution.

**A closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[additivity decision](decisions/A.md) and [independent review](decisions/A-review.md)
require disjoint support and challenge the effect of partition changes.

**R closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[reanalysis decision](decisions/R.md) and [independent review](decisions/R-review.md)
distinguish formula revisions from changed evidence in a
[paired replay](../docs/reanalysis.md). The host still has to establish
the chronology and scientific premises for any actual use.

**P closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[frontier decision](decisions/P.md) and [independent review](decisions/P-review.md)
keep ties and trade-offs visible under an unresolved constraint.

**E closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[expenditure decision](decisions/E.md) and [independent review](decisions/E-review.md)
reconstruct both denominators in the [transaction test](../tests/test_transaction.py).

**H closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[hierarchy decision](decisions/H.md) and [independent review](decisions/H-review.md)
distinguish containment, computation, allocation and actual contributions.
The two resource leads remain separate from this partition argument.

**V closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[indicator assessment](decisions/V-review.md) depends on the acceptance
of 23 with unchanged premises. Its addendum satisfies that condition.
The [decision](decisions/V.md) also relies on 01 and 11. Reconcile parents
first. Each derived decision pins all its parent decisions. An absent,
unverified or revised basis blocks reuse.

**06 closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[pooling decision](decisions/06.md) and [independent review](decisions/06-review.md)
cover [partition replay](../docs/pooling.md), baseline choice and
[assignment boundaries](discovery/allocation-pass.md).

**07 closed for the reviewed MI-1 scope on 2026-12-29 UTC.** See
[descriptive distributions](decisions/07.md), [citation follow-up](discovery/distribution.md)
and the [independent challenges](decisions/07-review.md). The 17 active
links and four superseded revisions do not qualify a population inference,
reference release or time-series model.

**08 closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[inference decision](decisions/08.md) follows the [discovery review](discovery/inference-scope.md)
and [survey pass](discovery/survey.md). The [independent challenge](decisions/08-review.md)
identified a superseded HTML premise. The [addendum](decisions/08-addendum.md)
confirms selection of the dated PDF revision. Twenty-eight active links inform
the [plan check](../docs/inference.md). The reader cannot authorize a
statistical procedure or compute a result.

**09 closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[uncertainty decision](decisions/09.md) and [budget](../docs/uncertainty.md)
use 22 active links. See the [edition check](discovery/uncertainty.md)
and [independent review](decisions/09-review.md). The [citation pass](discovery/propagation.md)
and [addendum](decisions/09-addendum.md) resolve the attribution question.
Approval of any particular model or interval requires separate evidence.

**10 closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[calibration decision](decisions/10.md) and [discovery follow-up](discovery/calibration.md)
use 12 active links. The [independent assessment](decisions/10-review.md)
records the original timing error and successful retest. A subsequent
test also preserves the reviewer's unrelated fitness control. The
[reader](../docs/calibration.md) cannot certify an instrument or infer
experimental effects.

**12 closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[decision](decisions/12.md) and [search reconciliation](discovery/reliability.md)
use eight premises. The [review](decisions/12-review.md) and [retest](decisions/12-addendum.md)
exclude an ISO abstract from support. The [rating summaries](../docs/paired-ratings.md)
are conditional on the submitted roster.

**13 closed for the reviewed MI-1 scope on 2026-12-29 UTC.** See
the [design decision](decisions/13.md), [discovery record](discovery/experimental.md)
and [independent challenge](decisions/13-review.md). The
[stage check](../docs/protocol.md) and [paired comparison](../docs/matched.md)
preserve deviations separately from established exclusions.

**14 closed for the reviewed MI-1 scope on 2026-12-29 UTC.** See the
[comparison decision](decisions/14.md), [discovery record](discovery/comparability.md)
and [independent challenge](decisions/14-review.md). The [reuse checks](../docs/reuse.md)
require evidence specific to the proposed use of historical observations.

**I closed for the reviewed MI-1 scope on 2026-12-29 UTC.** The
[unit decision](decisions/I.md) and [independent review](decisions/I-review.md)
depend on the reviewed versions of 08, 12 and 13. Reconstructing row
partitions cannot by itself establish independence or effective sample size.

The [composition and interpretation dossiers](series-dossiers.md) link
ten families of independent cases to scoped models and host duties.
They leave all branch selections open for formal review.
The [coordinate and specialist dossiers](coordinate-dossiers.md)
separate finite arithmetic from inspection of external methods.
The [offline foundation review](foundation-review.md) preserves both
pre-seal builds and their independent answer sets.
The [projection review](projection-review.md) joins the operation controls
to the second ZIP and records the independent trace comparison.
The [common operation decisions](common-assessment.md) distinguish
the candidate rules from the synthetic controls and retain adverse
predictions, independent replay and disagreements.
The [sample decisions](sample-assessment.md) record the scientific
limits of all 80 controls and link the separate five-family replay.
The [scalar assessment](scalar-science.md) retains the independent
mathematical review, control-specific decisions and all 30 diagnostic
location disagreements.

For the scalar decision record use the [scalar dossier](scalar-dossiers.md),
[combined register](operation-reconciliation.md) and [projection](projection-review.md).
Run the command below with byte-preserving stdout. Expected SHA-256
is `d507a03574eebfd7ef50b2f93bd269e9aa34135dc72b693cce7130eee2a82f42`.

```powershell
python -B -m research.scalar_assessment ../proposal-baseline/scalar.json ../operation-reconciliation.json ../projection-review.json > ../scalar-assessment.json
```

The [decision table](scalar-science.psv) addresses scientific roles.
Each decision resolves to the exact receipt in the scalar packet.
Read diagnostics against the [location convention](../docs/scalar-diagnostics.md).
The 30 developer controls retain independent class predictions only.
Their observed locations remain distinct from suggested inspection
locations. Replay the [additional challenges](diagnostic-review.md)
separately from the 136 controls. Neither set authorizes an operation.

The [coordinate assessment](coordinate-assessment.md) covers 84 controls
and separates calculation from specialist descriptor inspection.
Expected assessment SHA-256
`efd0663b76bdc96c425ec0e05cc33d3146bc298e29c31cd102f4f4736889c226`.

The [reference assessment](reference-assessment.md) joins the seven
definition reviews to the branch decisions, independent synthetic
predictions, replay results and conditional design rules.
