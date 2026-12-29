# Finite sample summaries

Development operation `measurement.sample.summarize(raw, expected_digest, system_bytes)`
accepts a [sample document](../schemas/domain/sample.schema.json). Bind the
canonical Commons Engine digest and the pinned unit system. Count requires
only the document and digest. All numerical results are conditional. The
reader checks the identities and structure of evidence references. Separate
qualification must verify the frame, method, permissible scale operations,
conversions, additivity and weights. No inference about a population follows
from computing these descriptive summaries.

## Frame and applicability

List the eligible IDs explicitly. A count is the cardinality of this set,
independent of value availability. Every other request binds one exact
rational per ID in one common unit, or a typed unavailable state with a
reason. Duplicate IDs or contributions outside the set invalidate the input.
Keep equal readings of different eligible observations. Bind rules for
repeats, allocation and exclusions before projection to this frame. An open
frame, absent eligible entry or missing weight or reading returns insufficient
support with no result. A zero weight cannot erase missing evidence. No
dropping, substitution, imputation or outlier removal occurs here.

In a closed empty frame count and sum are zero. Extrema, means and order
statistics are undefined. Sum requires declared ratio amounts and separate
additivity evidence including disjoint support. Min and max select one
extremum, preferring the first ID in sorted order for ties. The arithmetic
mean divides the sum of aligned numerical coordinates by the number of
observations. Interval coordinates support means but cannot supply an amount
total. Ordered numerical codes allow selection only, including the inverse
empirical rule. An arbitrary numeric encoding does not establish order.

A weighted mean divides the sum of value times weight by the sum of weights.
Relative weights must be nonnegative, and zero total weight yields undefined.
Group-size weights require group means and positive integer sizes. When the
target is the individual mean, verify the declared groups partition the
eligible population and the inputs are their exact means. Multiplying each
mean by its size reconstructs that group's sum. For disjoint groups of
sizes 1 and 4 with means 6 and 1 this gives 10/5. Equal relative group
weights give 7/2 for a different target. Do not pool subgroup percentiles
this way. The method must bind the target, grain and weight semantics.
Means retain the numerator and denominator for inspection.

## Rank rules

For a nonempty sample of size n use one-based sorted ranks. Declare an
estimator for every quantile. Require an exact probability p in [0,1].
This profile extends the interior definitions to select the minimum at 0,
maximum at 1 and the sole value throughout a singleton sample. No tail
extrapolation occurs. For interior p and n greater than one use these rules.

| Identifier | Calculation |
| --- | --- |
| inverse-empirical | Select the least integer rank at least np. |
| jump-average | At integral np average ranks np and np+1. Otherwise apply inverse-empirical. |
| linear-end-knots | Set h = (n−1)p. Start at rank 1 + floor(h) and advance the fractional part of h toward the next rank. |

Median uses jump-average at 1/2, selecting the middle value or averaging
the central pair. On 1, 4, 10, 28 the three rules at 1/4 give 1, 5/2 and
13/4 respectively. On 1, 2, 2 the empirical rank at 1/2 is 2 even though
three observations are at most the selected value. No frequency equality
or preference between estimators is assumed. See the [research log](../research/discovery/summaries.md).

Contributors are returned by rank with the upper interpolation weight.
For single-rank selections both IDs coincide and the weight is zero. ID
ordering makes tied contributors reproducible. An ID tie break conveys
no scientific distinction. Preserve the request for replay.

## Counterexamples

The [finite rank derivation](../sces/artifacts/methods/finite-quantiles-2.md)
and [method selection record](../research/discovery/quantile-challenges.md)
explain how the intended question constrains the estimator. Revision 2 of
the [reference candidate](../registry/candidates/reference/empirical-quantile.json)
uses the [reproduced replacements](../sces/artifacts/reproductions/rank-2.md).
The first four derived rank records remain excluded.
For a finite sample a rank selects
one observation. The count of observations at or below that value can be
larger. Interpolation and averaging can also change under a nonlinear
recoding that preserves every rank.

For 0, 1, 1, 10 the mean is 3, the median 1 and the range 10. Subtract
the first quartile from the third with one estimator throughout. Inverse
empirical gives 1, jump average gives 5 and linear end knots gives 5/2.
The tail observation remains in the frame. The [research record](../research/discovery/summary-pass.md)
explains the limits of outlier labeling and estimator choice.

Compare groups (0,0,0) and (0,10,10) with groups (0,0,10) and (10,10,10).
Both pairs report group medians 0 and 10 with equal group sizes. The pooled
inverse empirical half quantile is the third ordered observation, respectively
0 and 10. Group sizes cannot recover the missing ranks. A group quantile
cannot stand in for an observation in this pooled calculation. A summary
of groups as subjects needs its own separately qualified frame.

## Operational bounds

Visit IDs in sorted order. Sort values by stable bottom-up merges, doubling
run width from one. Each merge of lengths a and b needs at most a+b−1
comparisons. For 65536 values the 16 passes use at most 983041 comparisons.
Unit checks share the same arithmetic budget. Exact arithmetic bounds on
intermediates still apply. The frame admits 65536 IDs, counting one sample
scalar per eligible entry or two for weighted inputs. Unknown estimators,
unimplemented grains and capacity limits raise UnsupportedOperation. Invalid
probabilities, scale violations and contradictory membership raise DataError.

Run `python -B -m research.check_sample_limits` for the full size probe.
[Ordinary tests](../tests/test_sample.py) cover ranks by direct counting,
ties, weights, typed gaps and malformed membership. These development
checks do not constitute independent release qualification.
