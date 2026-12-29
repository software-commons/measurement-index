# Scalar procedures on resolved inputs

Use the procedure concept in VIM 2.6 to distinguish a declared calculation
from its application. All formulas and local choices below belong to this
model. Assume exact finite rationals with positive denominators, distinct
Boolean truth values, compatible inputs and permitted changes of coordinate.
Numerical statements concern defined inputs only. Arithmetic resource limits
and deterministic diagnostics are separate reader obligations.

1. Additive. Write f(x) = ax+b for a common permitted recoding of levels,
   with a positive. Differences transform by g(x) = ax. Combine two
   compatible differences or add a difference to a level. Subtract levels
   in one aligned frame. Apply absolute value to differences.
2. Multiplicative. Rescale two quantities by positive rational factors a
   and c respectively. Use ordinary multiplication and division. A quotient
   requires a nonzero divisor. Retain the product or quotient kind separately.
3. Power. Fix an integer exponent n. Use an ordinary integer power when
   defined and exclude zero raised to any nonpositive exponent. Rescale
   the base by a positive rational factor a. Never rescale the exponent.
4. Order. Compare exact rational codes under a shared strictly increasing
   recoding on the compared set. Also consider equality of two Boolean
   values under a common injection. No rounding tolerance.
5. Completion. For and, or and not, let a known Boolean admit just its
   given value. Let an unavailable Boolean admit both truth values for
   this calculation alone. Enumerate the Cartesian product of local
   choices, including when two inputs could share a cause. Use ordinary
   conjunction, disjunction and negation. A singleton output set fixes
   the value. This is a conservative local model with no inferred
   correlations. A fixed value never erases diagnostic obligations.
6. Selection. A known Boolean guard chooses the first branch if true,
   otherwise the second. Both branches have one common result type.
   Consider a shared permitted recoding of branch values with guard
   truth preserved. For an unavailable guard the local profile withholds
   the result without evaluating either branch, even for equal constants.
   This last convention is a policy choice.

No permission for empirical comparison, unknown-value substitution,
automatic unit matching, cancellation of overlapping support, admission
or release is implied. Claims about the result of a calculation do not
authorize dropping, reordering or evaluating additional operands.
