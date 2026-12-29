# Conditional pairwise agreement

Use `measurement.agreement.assess(raw, expected_digest, system_bytes)` with a pinned [request](../schemas/domain/agreement.schema.json), its Commons Engine canonical SHA-256 and the aligned unit system. See the [synthetic example](../research/agreement_example.py) and [vocabulary review](../research/discovery/vocabulary-comparison.md).

## Preconditions

Keep two questions separate. [Comparability](../sces/records/claim/metrological-reference--1.json) concerns a common kind and traceable reference. The [pair criterion](../sces/records/claim/metrological-pairs--1.json) instead concerns results for one specified measurand. A common definition digest alone answers neither. Independently check traceability, target identity, distinct result identities, protocol, context, uncertainty model and applicability before interpreting the numerical predicate.

This narrow profile accepts 2–64 distinct result IDs, exact scalar coordinates in one unit, a symmetric positive semidefinite covariance matrix of their deviations and a justified positive common factor k. Each matrix cell carries both coordinate units. Resolve the supplied basis references outside the calculation. No assumption of independent readings, normality or global confidence is supplied. The caller must support the choice of factor for the entire set.

## Exact test

For each unordered pair i,j the variance of the difference is Vii + Vjj − Vij − Vji. Expand the covariance of the difference with itself by bilinearity. The two cross terms enter with negative signs. This agrees with the [direction check](../sces/records/claim/metrological-correlation--1.json). Compare the squared coordinate difference with k² times this variance. Both sides of the original absolute-difference test are nonnegative, so squaring preserves the strict inequality. Retain the variance, squared quantities and boundary flag for every pair. Equality fails even when both sides are zero. A zero-variance case needs particular scrutiny of model adequacy.

The synthetic readings 0, 1 and 2 with unit variances, zero covariances and factor 1 have squared limit 2. The two adjacent squared differences are 1 and the extreme squared difference is 4. Two passing pairs cannot justify transitive closure. At unit difference, changing covariance from zero to 1/2 brings the squared limit down to 1 and the pair fails at equality.

Any missing coordinate or matrix entry withholds a set verdict. Malformed alignments and detected impossible covariance are errors. Unsupported capabilities or resource exhaustion return no decision. A conditional failure identifies a failed inequality only. It cannot identify a cause, authorize observation reuse, establish equivalence or rank alternatives.
