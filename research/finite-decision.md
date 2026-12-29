# Investigation decisions for the six finite references

Accept the following conditional findings against the [third inspection
ledger](obligation-review.md), SHA-256
`e963c4ff53fc4e725c4ef73778d5146348300558d6f57e4bd53383b0dcf143ba`.
The ledger scopes bind the exact subjects, branch controls, diagnostics,
use restrictions and revisions. Apply these decisions to the six named
operations, their six regular branches each and the six named references.
Scope includes the conflict controls and supplements. No selection,
actual measurement validity, live permission, protected approval or
downstream challenge is decided here.

Use the [revised premises](amendment-review.md) for 08, I and D.
Membership, frame closure and individual weighting must be justified.
Even proven unique IDs cannot establish independent sampling or
replication. Preserve the [original role limits](branch-decisions.md)
and [replay restrictions](reader-replay.md). Local conventions and
malformed-input examples with no retained roles supply no scientific
premises. Keep the three separate [conflict supplements](conflict-predictions.md)
for count, mean and quantile.

## Operations

### count

The cardinality of a set of resolved eligible identities counts one per
identity. A bijection preserves cardinality. Only a proven disjoint
union licenses summing the component counts. Require external identity
reconciliation and a complete membership partition.

- Supported c01 and c02 yield four and zero. The latter need not mean
  the frame is empty.
- Counterexample count-counterexample repeats a. Distinct cardinality
  stays four. The strict sample input rejects repeated IDs.
- Missing c03 and c04 withhold the result for open membership,
  including when the extract is empty.
- Malformed count-malformed rejects a string in place of a Boolean.
- Unsupported count-unsupported declines an unknown profile.
- Unauthorized mixed-grant/count withholds crossed uses of c01 and c02.
- Conflict in the upstream partition precludes a closed count. Dropping
  a pending member and claiming closure could falsely return three.

### intersection

An identity belongs to the intersection exactly when it belongs to both
operands. Intersect definite memberships for the guaranteed set and
possible memberships for an outer bound. A pending membership in one
operand cannot affect an identity excluded in the other. Do not infer
independent membership choices from these bounds.

- Supported membership-I1 resolves b among four. I2 gives an empty
  intersection despite pending inputs. For I2 the successor withholds
  finite-share entirely, including the narrower historical reading.
  Retain series-membership as context and guard-replay and guard-trace
  as host duties. Use finite-share as context for I1 and a limit for I3.
- Counterexample I3 defeats containment by counts alone. The denominator
  omits b.
- Missing I4 leaves b pending and withholds a point.
- Malformed I5 lacks the rule. Unsupported I6 changes the version.
- Unauthorized I7 changes the frame even if counts agree.
- Conflict I8 puts a in two parts of one partition. Reject the input.

### divide

For inputs transformed by positive factors a and b the quotient
transforms by a/b when the denominator is nonzero. Require compatible
semantics and derive dimensions by subtraction of exponents. Translation
need not preserve the quotient. Neither the sign nor size alone verifies
the intended denominator.

- Supported divide-negative gives −3/4. A zero numerator with a nonzero
  denominator gives zero in divide-zero-top.
- Counterexamples divide-zero-bottom and divide-both-zero are undefined,
  including 0/0 where no unique quotient exists.
- Missing divide-gap keeps the unknown denominator and divide-conflict
  preserves the conflicting numerator.
- Malformed arity/divide and unsupported type/divide carry the
  [class-only decision](../docs/scalar-diagnostics.md). Keep both
  location discrepancies. Empty arguments have no evidence role.
- Unauthorized scalar-grant/divide does not transfer between −3/4 and
  zero, or survive a failed final authority check.

### mean

For n positive and equal weights 1/n, the common affine recoding ax+b
moves the arithmetic mean by that same map because the weights sum to
one. For aligned disjoint groups, multiplying each mean by its positive
group size recovers the original sum. Divide the combined sums by the
combined size. This argument does not license treating each group as
one equally weighted individual.

- Supported a01 yields −11/18. In a06 the equal readings belong to
  distinct IDs, so the sum 12 divided by four gives three.
- Counterexample a02 has zero observations, leaving division undefined.
- Missing a03 has an unresolved numerator term. In a04 an omitted four
  could move the mean from one to two.
- Malformed a05 fails the profile's scale requirement. Cubing one and
  nine before averaging gives 365, while cubing their mean gives 125.
  Preserve competing views outside this convention.
- Unsupported mean-unsupported cannot interpret a future grain.
- Unauthorized mixed-grant/mean cannot cross a01 with a06.
- A conflicting required reading in the a01 supplement blocks the mean.

### quantile

Preserve the exact estimator. Strictly increasing relabeling preserves
sorted position, including the selected inverse rank and equality classes.
Interpolation requires additional spacing assumptions. The following
broader operation controls do not add estimators to the reference.

- Supported q01 selects one. q07 uses ordinal codes only in the broader
  operation. It selects two with one strictly below
  and three at or below. q02 and q11 check jump averaging at a jump
  and away from it, returning 5/2 and five. q03 checks linear
  interpolation giving 13/4. q08, q09 and q10 return −5, three and
  −4/3 by local endpoint and singleton conventions only.
- Counterexample q04 has no minimum on an empty sample.
- Missing q05 can change the upper endpoint. In q06 an omitted six can
  change a midpoint. Require the complete frame.
- Malformed q12 lacks the required spacing. q13 falls below zero even
  on a singleton. q14 exceeds one on a two-item sample.
- Unsupported q15 leaves the estimator unknown.
- Unauthorized mixed-grant/quantile cannot cross q01 and q03.
- A conflicting required reading in the q01 supplement blocks selection.

### ordinal-map

Preserve the declared order on the exact categories. For a strictly
increasing one-to-one recoding, two labels agree exactly when their
images agree. Unanimity survives that recoding. Distances need not.
A mathematical recoding alone cannot establish interchangeable
instruments.

- Supported mapping-O1 preserves the sequence z, a, m and O2 preserves
  first, middle, last.
- Counterexample O3 reverses order. Missing O4 stays unobserved.
- Malformed O5 omits a required category. Unsupported O6 has an
  unfamiliar profile.
- Unauthorized O7 has no transferable grant even with equivalent order.
- Conflict O8 preserves disagreement under valid relabeling.

## Reference decisions

Apply the [independent recalculation](finite-support.md), all 31
[claim applications](reference-science.psv) including the 18 narrowed
uses and the [design review](design-review.md). The finite adapter
checks the selected inputs and the supplied findings. No generalization
to a different reference edition follows.

- **eligible-count 3.** Accept c1–c5 within the declared frame.
  Reconcile records by opportunity before counting. c2 contributes one
  even with two reports. Retain unresolved closure and reject foreign
  IDs. Selection lists cannot certify local enumeration.
- **proportion 3.** Accept p1–p5 with the same identity grain throughout.
  For subsets N of D, cardinalities obey 0 ≤ |N| ≤ |D|. A positive
  denominator gives a share in [0,1]. For p5 the known counts are one
  and two but pending membership blocks an exact value.
- **exposure-rate 3.** Accept e1–e5 for the stated half-open windows.
  Use a union within each subject and sum tagged contributions across
  subjects. Require consistent units and clock handling. No hazard
  model or rate cap follows. Cost and clock examples cannot establish
  complete event capture.
- **sample-mean 4.** Accept m1–m5 with individual grain, aligned
  interval or ratio values and equal weighting independently justified.
  Neither a survey analogy nor a two-temperature illustration establishes
  local comparability.
- **empirical-quantile 3.** Accept q1–q7 only for inverse empirical
  selection of individually aligned interval or ratio readings.
  Use one-based max(1, ceiling(np)) on a nonempty complete
  sample. ID order identifies the contributor in a tie. The endpoint
  and singleton extensions are local. Do not infer a pooled quantile
  from group quantiles in general.
- **ordered-judgment 2.** Accept j1–j5 for the fixed panel and
  independently validated use. Preserve the original sparse ratings
  and the unobserved roster slots in j3 and j4. Disagreement survives
  the gap. Without disagreement the gap still defeats unanimity.
  The single-panel request locates j5 at /input/row in place of the
  historical /left. The unrecognized code is rejected in both cases.
  No reliability estimate or linking warrant follows.

Revisit affected decisions on any change of source, scope, code,
case, permission, or recorded authority. Preserve prior results for replay.

## Independent review

The independent disposition reviewer accepted the 48 conditional
findings in draft
`3d0e879b15d961aac41b9191dd5c73301da9a548fe05a4e026b37e9761c6438f`
subject to the I2 evidence exclusion and the quantile scope and
sample-size corrections incorporated above. The reviewer reconstructed
48 scope digests and checked direct parents, 12 bodies, 57 controls
and 32 historical cases. The review covered 41 distinct claim records
and 159 distinct retained uses, including 18 narrowed uses. Membership
I2 loses one further use, counted once across both rows. Nine controls
have no retained role. The three separate conflict supplements replayed
with their recorded digests. Neither 08 nor I relies on sensitivity-units.
I and D retain the revised 08 scope. No new source qualification or
protected decision was made.
