# Reading the operation briefs

Run `python -B -m research.operation_briefs` in the exact source checkout
with the [pinned engine and policy](../docs/governance.md). Preserve full
stdout as bytes, exit code, checkout identity, runtime identity and digest.
Compare stdout byte for byte on replay from the same inputs. The report
uses sorted UTF-8 JSON with compact separators and one final LF. A failed
control gives a nonzero exit after writing the report. An aborted run has
no usable report. Zero means the sampled controls matched at this stage.

## Review path

Read adverse.controls by case ID with the [challenge predictions](challenge-oracle.psv),
[construction notes](challenge-oracle.md) and [independent replay](adverse-review.md).
The arithmetic cases preserve differences of one around the first
integer gap in binary64. The logical cases distinguish a decisive
result with retained diagnostics from propagation of a missing guard.
The frame cases reject duplicates before computing count or sum.
No silent repair is allowed. An unfamiliar count profile and unfamiliar
grains return unsupported interpretation. The report pin covers exact
diagnostics as well as the prospective refusal classes.

Every branch now has at least one development sample. Inspect the
boundary and origin of each case before relying on that count. In
particular, the 30 developer-supplied scalar checks retain that origin.
Their [independent replay](scalar-static-review.md) agreed with each
error class. The [observed row pins](scalar-static-pins.psv) bind the
actual diagnostics. All 30 path predictions differed. The reader
identifies the operator for an arity error and the affected literal
for an unsupported type. The reviewer predicted the argument array
and the type field respectively. Neither profile promises those exact
field paths. Retain both observations under independent_replay and
reassess any stronger path requirement before approving an edition.
The matched flag compares the original developer expectations.

Read mixed_grants.controls by operator with the [paired cases](mixed-grant-oracle.psv)
and [predictions](mixed-grant-oracle.md). The sample, linear and specialist
reports supply the underlying checked inputs and reference results.
The grant probe calls only the reader for the original case. Inspect
the [replay review](mixed-grant-review.md) and compare the complete
report digest. A new estimator, weight basis or covariance matrix changes
the input scope even when the same reader can accept both requests.

The six specialist cases authorize only historical inspection of a
synthetic description. The external decision snapshot and recognized
features are included in the bound input. Each substitution changes one
premise decision with the descriptor held fixed. No specialist algorithm
is executed. These cases do not test a transition in feature support.

Read scalar_grants.controls by operator. The [paired selections](scalar-grant-oracle.psv)
and [predictions](scalar-grant-oracle.md) use the same exact programs
and answers as the flat scalar checks. Each historical decision covers
one complete program and input object. The second case has an independently
checked answer in the flat run. No replacement calculation is permitted
in the historical probe. Inspect visits, admission, finish and changed
scopes in the [replay review](scalar-grant-review.md). The full report
pin covers both requests, both expected envelopes and the observed replay.
The individual matcher checks the authorized calculation and refusal
traces. Use the integrated report check for changes to alternate answers.
Any change requires a new assessment. For if the unvisited branch carries
a typed absence. Both selected results are known.

Use binding.controls with the [predictions](binding-oracle.psv) and
[assumptions](binding-oracle.md). The [independent review](binding-review.md)
binds [inputs](binding-requests.psv) and [outputs](binding-results.psv).
Each seventh input includes a historical request and a replacement.
Compare the original calculation with the corresponding first case.
Check admission again with the replacement and at result release.
The historical probe binds the listed reader files. The synthetic
composition code is separately covered by the report source inventory.

The M cases exercise quantity method validation through derivation.
Evidence pins establish identity only. A3 checks a separately supplied
proxy decision. Other A cases ask whether required labels match under
a pinned rule. In C the host compares elapsed durations only after
a valid match and a known conversion. False at 2001 ms is a valid
comparison with a two-second limit. An unsupported meaning leaves the
predicate unanswered. The limit belongs to this synthetic request.

The separate near-ceiling regression in tests/test_operation_briefs.py
supplies an excluded discrimination premise. Equal means and a narrow
interval cannot override that decision. It does not infer a sensitivity
limit from the observed endpoint fraction.

Read trace.controls against the [prospective cases](trace-oracle.psv)
and [scope notes](trace-oracle.md). Compare the [requests](trace-requests.psv)
and [outputs](trace-results.psv) with the [independent review](trace-review.md).
Their digests use the common canonical encoding. E4 also checks field
order before serialization because canonical object keys are sorted.
E2 and E4 have no approval and carry the more specific unresolved status.
E2 retains a decisive false with a missing revision. E4 retains null
equality for that revision. One shared evidence key cannot demonstrate
the contribution of each individual read.

The host checks for withdrawal, stale rules and edition conflict in E7,
E8, C7 and C8 are isolated preconditions. They exercise no reader call.
C4 through C6 stop at construction. No test grants current authority.
The separate withdrawn rule evidence regression checks suppression of
the result even with known input fields.

Read diff.controls against the [prospective predictions](diff-oracle.psv)
and [construction notes](diff-oracle.md). The two sides have separate
directories and independent owner mandates. Preserve each ordered list
of ZIP bytes, namespaces and trusted document digests. A previous
foundation cannot satisfy a missing successor input. R7 checks the
owner mandate during loading. It makes no current permission decision.

Compare exact [request](diff-requests.psv) and [result](diff-results.psv)
digests with the [independent replay](diff-review.md). These regression pins follow the
prospective predictions and also bind diagnostic wording. R2 marks the
unchanged formula for dependent review. R3 changes only traced evidence
among record fingerprints. A locator change alone cannot establish
withdrawal. All successful comparisons leave compatibility unassessed.

Read access.controls with the [offline scenarios](access-oracle.psv)
and [assumptions](access-oracle.md). The requests retain exact ZIP bytes
as base64 and separate synthetic receipt and trust inputs. Check the
[reviewed input digests](access-requests.psv) before execution. C3 and
O3 apply additional host checks to the unchanged inputs of C1 and O2.
Use the pinned Commons Engine. D8 swaps the archives between the two
fixed paths so the reader encounters both orderings. Neither ordering
may resolve an ambiguous edition.

Read the boundary on each control. C4 through C8 exercise prerequisites
of describe. C7 stops at receipt construction. The other four stop during
opening. C3 and O3 record narrow host decisions about the absent calculation
and absent authorization. O6 obtains exact bytes, then makes a separate
domain inspection of the same pinned package. The domain reader verifies
its own bytes. Missing required meaning prevents interpretation even when
the common operation is available. No unverified file supplies input.

The access series checks package identity and capability boundaries.
It grants no authority for scientific use. Separate regression tests
replace the local ZIP after loading and check retained bytes, historical
and unqualified retrieval, and failure on a fresh read of the altered ZIP.

Read bounds.controls with the [budget and precision cases](bounds-oracle.psv)
and [independent arithmetic](bounds-oracle.md). Verify all sixteen inputs
and the two changed operands against the [reviewed request digests](bounds-requests.psv)
before spending the budget. B2 and B3 are consecutive
observations of one execution on a fresh meter. Verify each result and
counter, retain the last successful call and bind its summary to the next
attempt. The refusal reason distinguishes budget exhaustion from excessive
integer size. The unchanged counter after refusal is a reader regression
check. No million-node expression is built or authorized.

The enclosing scalar profile carries typed gaps and rejects malformed or
unknown syntax before evaluation. B6 has no square-root operator. P5 uses
a noninteger exponent in a known operator. Neither provides a numerical
approximation. P3 tests an excessive intermediate before reduction and
P6 a denominator one bit beyond capacity. B7 and P7 retain the original
historical grant when a single rational operand changes. These cases test
capability boundaries and confer no scientific warrant for a method.

Read mapping.controls with the [independent mapping cases](mapping-oracle.psv)
and [declared forms](mapping-oracle.md). Before replay check the exact
[independently reconstructed requests](mapping-requests.psv) by ID.
The first and seventh inputs coincide in each group. Only the second
input can serve as the named substitution. Validate the complete map before
returning any label. L4 checks missing bytes at the host alone. L8 keeps
the queried entry intact but collapses two source categories. O3 preserves
a bijection while reversing the declared order. O4 and O8 use the mapped
judgment reader. Its finite map passes, then a gap or disagreement in the
panel prevents a comparison. These cases exercise missing and conflicting
observations in context. They do not impute a category or establish a
missing-value response inside recoding. The host independently supplies
support for the original pair of forms, purpose, operation and link.
L7 changes the exact key and O7 replaces the pinned map. Both changes
require a new historical scope. Separate regression checks for repeated
decoded JSON keys and changes to the link are outside the case counts.

Read order.controls with the [independent cases](order-oracle.psv) and
[derivations](order-oracle.md). R3 returns a valid false result. R8 and G8
test mixed truth with supported bounds. Separate host conflict regressions
withhold the Boolean or screening before arithmetic. Those two additional
checks and the interval preference enumeration are outside the case counts.
G3 keeps a known guard violation alongside a missing objective. G4 and G8
return a frontier over the two complete alternatives only, with insufficient
evidence for the entire roster. P2 reverses one preference without changing
the measure's direction. P3 permits equality and cannot establish dominance.

The synthetic host supplies premises for the exact original request outside
the measurement data. Each seventh case binds these premises to a named
historical operation. Substituting an endpoint flag or preference under
the old grant must prevent admission and release. The controls make no
claims about real evidence, preferences, eligibility or current approval.

For membership, history and order the synthetic host also takes a separate
inspection digest before admission. Compare the four inspection traces
against this digest and the declared body and entry. This detects altered
reports under a trusted host. It does not authenticate the host. History
and order bind the rational schema used by nested references. These source
and receipt changes require fresh synthetic grants and new report bytes.
Earlier reports remain reproducible at their original commits.

Read history.controls against the [independent history expectations](history-oracle.psv)
and [scope notes](history-oracle.md). S2 keeps work on a parallel branch
that finished before the baseline and entered through the join. S4 checks
the host alone. A missing record prevents invocation of trace. This samples
the host precondition in the sequence brief and supplies no missing-data
behavior inside trace. A supplied record with the wrong digest is rejected.
I3 counters duplicate effort by preserving the original two-event totals.
I4 retains known support and the missing reason without closing a censored
interval. The delta assessment can match while a break blocks subtraction
or an unavailable reading leaves the answer unresolved.

Each historical substitution binds the named operation and all request
inputs under the same synthetic host as membership. S7 changes only the
baseline in the document and updates its derived content address. D7
retains the history, unit system, rule and assessment. None of these
fixtures establish the external truth of a premise or a current approval.

Use membership.controls with the [finite frame answers](membership-oracle.psv)
and [independent derivation](membership-oracle.md). Partition uses the
materialized predicate. Each binary operation consumes those partitions.
Missing cases check bounds and withhold the proportion. Conflict cases
reject inconsistent input before combination. The unfamiliar profile
tests unsupported interpretation at entry to the whole request.

For each first case the synthetic host binds that operation, the input
profile, declaration, rule, output, reader files and original request.
It checks historical admission, calculates with the local reader and
rechecks before release. A frame change under the same grant must fail
both fresh admission and a final recheck against the original start.
Host features and approvals are fixtures. The replay fixes the historical
host state and does not demonstrate live authority or production refresh.
Exact traces and diagnostic details supplement the independent answers
as developer assertions. No result here qualifies an operation edition.

Use quantity.controls with the [independent answers](quantity-oracle.psv)
and [scope notes](quantity-oracle.md). Each of five operations has two
positive controls, five other required branches and a separate conflict.
For literals the missing or conflicting operand belongs to the enclosing
product. R3 checks a cycle in the skipped branch. C8 challenges consistency
of the conversion table. The five authorization cases replay synthetic
historical grants through reviewed_derive. Each first confirms the known
result, then changes an argument under the same grant. Only the input pin
may change in scope. No real approval is issued. Exact diagnostics, trace
details and receipt checks are developer assertions. These development
samples give no operation admission or release credit.

Use linear.controls with the [coordinate expectations](linear-oracle.psv)
and [covariance expectations](covariance-oracle.psv). Each operation has
two numerical answers, a missing case, a malformed case, a counterexample
and an unsupported case. A complete but dimensionally transposed request
or a symmetric matrix giving an impossible variance challenges a proposed
calculation. A deleted axis or asymmetric input instead challenges the
required structure. The 65-axis case checks the documented reader limit
even though the schema also limits size. The covariance cases use an
identity map to inspect an already supplied covariance. No sample
covariance estimator is tested. See the independent
[linear](linear-oracle-review.md) and [covariance](covariance-oracle-review.md)
scope notes. Request encoding, trace paths, metadata and unit assertions
are developer checks. No authorization branch is exercised here.

For the six specialist descriptions, use the [answer sheet](specialist-oracle.psv)
and [independent reading](specialist-oracle-review.md). The reading preceded
the explicit status table in the [contract](../docs/specialist.md).
Each specialist.controls key identifies one scenario. Only the interpretation
and common inspection restrictions have independent expectations. The
developer additionally checks the trace, absence of extra fields, decision
bindings and diagnostic location. Each descriptor is synthetic. The
adverse premise is supplied by the host. No scientific method is run.
Baseline samples description support, feature samples semantic refusal
and conflict remains separate. Inspection alone never samples the
authorization gate.

1. Find the operation in `briefs`. Its task gives the question, route,
   premise IDs, intended result, adverse scenario and directly linked leads.
   Use [the charter](charter.md) for premise scope. Every ledger branch
   retains its own open requirement. Check the [common](common-review.md)
   or [scalar](scalar-review.md) profile or the [finite sample review](sample-review.md)
   for input types, assumptions,
   exclusions, numerical limits and user choices where available.
2. Look up each case by ID in `common.controls` or by the id field in
   `scalar.controls`. For sample profiles use the ID in `sample.controls`.
   Inspect inputs, expected and observed outputs,
   diagnostics, explanations and comparisons. The candidate claim keys on
   common cases lead to the evidence map, including conditions, limitations,
   rights, citations and revalidation triggers. Inspect artifacts in the
   checkout using the [inventory](README.md#reproducing-the-review-inventory).
   Links on a task are research leads. They cannot establish branch authority.
3. Count cases, sampled branches and independent answers separately.
   A common case names its intended branch. For flat scalar controls a
   known value samples arithmetic or Boolean success, an unknown samples
   missing input and an undefined result challenges the operation domain.
   A false Boolean is a successful evaluation. The developer's wrong arity
   and unfamiliar type checks sample malformed and unsupported inputs.
   Conflict controls contribute to the case denominator separately. They
   cannot satisfy the missing or unauthorized branch. The independent
   answer label covers the supplied expectations only. Envelope construction,
   supplemental assertions and local execution remain developer work.
4. Read `ungraded` as branches with no sample here, even when other
   development tests exist. A branch with any mismatch is failed. The global
   failed list also includes conflict failures. Missing dispute and correction
   histories are null. Retain failed reports and link corrections in a new
   review. A matched example leaves the obligation open.

## Release boundary

This index of work in progress does not establish independent execution,
scientific applicability, selected claims, qualification of a full operation
edition or authorization. In particular the flat scalar examples cannot
exercise measurement ownership, dimensional alignment or admission.
Before admission complete the [operation review](https://github.com/software-commons/.github/blob/efaa64cf272f219f03ea78433f0db3d05182d8a3/templates/OPERATION_REVIEW.md)
against the exact proposed artifacts. Bind scope, cutoff, dataset, schemas,
rules, evidence closure and reader. Require independent reproduction,
disposition of all disagreements, protected approval and replay. Preserve
each prior receipt and repeat affected review after material change.
