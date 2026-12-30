# Explicit linear propagation

Development only. The [schema](../schemas/domain/linear-covariance.schema.json)
and [test inputs](../tests/test_covariance.py) describe a conditional operation
on **deviations** with finite second moments. Call
`measurement.covariance.propagate(raw, expected_digest, system_bytes)`.
Pin the canonical Commons Engine encodings of the model document and its unit
system. The model and input covariance evidence references require separate
verification. The reader cannot establish linearity, the population or the
adequacy of any estimate by checking arithmetic.

Use one named input per source coordinate. Reuse the same coordinate in every
output that depends on it. Express distinct but correlated inputs with their
full covariance, including any dependence from common causes. A supplied zero
is an assertion requiring justification. Nothing infers independence.

The input and output maps assign coordinate units. Every covariance cell
declares row and column units in order, denoting their product. Every linear
coefficient declares the output and input units in order, denoting their
quotient. Use differences on shifted scales. No origin offsets or implicit unit
conversions apply. Units cancel through the two products and leave output unit
pairs. Preserve semantic kinds and the external basis for each coefficient.

## Calculation and limits

For a declared real linear map C and centered input D, the centered output
is CD. Expanding the finite product and taking expectations entry by entry
gives E[(CD)(CD)ᵀ] = C E[DDᵀ] Cᵀ. An additive constant cancels on centering.
A difference therefore has variance v₁ + v₂ − 2u₁₂. The input variances 4
and 9 with covariance 3 give 7 for the difference and 19 for the sum.
No root, confidence interval, coverage probability, distribution, sample-size
correction, nonlinear approximation or implicit model solution is supplied.

The input must be symmetric. Reject a negative diagonal. For a positive pivot
p with remaining column b and block B, completing the square leaves
B − bbᵀ/p after removing the leading square. For a zero pivot the rest of
its row must vanish, since a nonzero cross term can have either sign and
arbitrarily large magnitude as the leading coordinate varies. Repeating this
test checks positive semidefiniteness without requiring invertibility. A
shared input may legitimately produce a singular output. For any output
direction v, its quadratic form equals the input form on Cᵀv.

Supply both triangles including mirrored missing entries with reasons. An
incomplete covariance receives structural, symmetry, diagonal and pairwise
checks only. It is never certified as completable. Missing coefficients or
covariances return insufficient support and paths, with no numerical result.
Malformed inputs, mismatched pins, units and detected contradictions raise
DataError. Unknown profiles, more than 64 axes on either side or scalar
budget exhaustion raise UnsupportedOperation. The shared budget includes
unit resolution. Evaluation uses sorted labels and exact rational arithmetic.
All numerical results remain conditional, with evidence status unverified.

## Exact evaluation order

Use the corrected domain reader. The historical reference library
predates the incomplete-pair comparison correction. Never use that
library for a new covariance assessment.

Resolve units, then read both matrices. Visit coordinates in sorted
label order throughout. Check the input lower triangle by row including
the diagonal for mirrored values and availability, nonnegative variances
and forbidden nonzero coupling to a known zero variance. These equality,
zero and sign tests cost no scalar calls. Complete this scan before
testing pairs. A missing coefficient alone does not make the covariance
incomplete.

* If any covariance cell is missing, visit each pair i > j by row and
  then column. Skip only if a diagonal or the pair value is missing.
  Multiply Uii by Ujj, square Uij by multiplication, then compare the
  two reduced products with the [exact core](exact.md). Charge all three
  calls even for zeros or equal products. Bound both comparison cross
  products before deciding order. Reject a smaller diagonal product.
  Stop on the first error or unsupported step.
* Otherwise work on the upper triangle. At pivot k reject a negative
  pivot. A zero pivot requires a zero remaining row and skips elimination.
  For each i > k with nonzero Aki, divide Aki by Akk once. For each
  j from i through the last column, multiply this factor by Akj and
  subtract from Aij in place. Do both calls even if Akj is zero.
  Skip the entire update for a zero Aki. No additional pair pass runs.

Only after validation return insufficient for remaining gaps. Otherwise
for each output row i compute dot products with every row of U, then
dot that intermediate row with each map row j up to and including i.
Mirror the results without further arithmetic. Each dot starts at zero
and charges one multiply then one add per coordinate, including zeros.

The descriptive source study is [tracked separately](../research/discovery/model.md).
The derivation above is a development argument for this explicit operation.
It carries no scientific publication or applicability decision.
