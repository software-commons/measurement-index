# Comparing logarithmic levels

The [profile](../schemas/domain/log-level.schema.json) represents a
logarithm symbolically. The [comparison](../measurement/levels.py) takes
positive exact rational magnitudes x and y and references a and b.
All four share one verified ratio basis with common units, kind and
physical zero. The host supplies a pinned canonical request digest and
understood pairs of kind and canonical basis-reference digest. Resolve
the fully qualified basis, exact bytes and applicability before use.
A claimed common basis in the request is insufficient. Neither a label
nor the output unit permits crossing kinds.

The expression is coefficient times the logarithm of the dimensionless
ratio. Follow the [limited source readings](../research/discovery/levels.md)
level-field, level-power, level-decimal and level-square, revision 1.

| Input kind | Output | Base | Coefficient |
| --- | --- | --- | --- |
| field amplitude | Np | e | 1 |
| power | Np | e | 1/2 |
| field amplitude | dB | 10 | 20 |
| power | dB | 10 | 10 |

Both bases exceed one and all coefficients are positive. For u < v
positive, the integral of 1/t from u to v is positive, so ln(v) exceeds
ln(u). Dividing by the positive ln(10) retains that order. Thus a ratio
comparison determines the exact level order with no transcendental
evaluation. A ratio below one has a negative level. A ratio of one
means zero level, not zero input. With a squared amplitude ratio the
power expression agrees by the logarithm product law. Never infer that
physical relation from the numbers alone.

## Reference policy

* **same-reference** requires a = b. Preserve a known mismatch even
  when another magnitude is missing.
* **rebase-right-to-left** asks for ordering against a common reference.
  Rewrite y/b as (y/b)(b/a) = y/a before comparing to x/a. The inverse
  multiplies by a/b. Record both original ratios, multiplier and adjusted
  right ratio. The log shift is additive and cancels between levels
  sharing the reference. This does not compare relative performance
  against distinct local targets.

For x=2, a=1, y=3 and b=10, the separate ratios are 2 and 3/10. Changing
the reference makes the second ratio 3. The strict policy declines and
the explicit change gives order −1. Order 0 indicates equality, and +1
means the left level exceeds the aligned right level. No preference,
uncertainty, statistical significance or observation reuse follows.

Reject missing fields, malformed values and pin substitution. Preserve
explicit gaps. An unsupported kind, policy, symbol or unresolved basis
meaning blocks interpretation. Nonpositive inputs violate the declared
domain. When no established violation applies, gaps withhold a result.
The [arithmetic budget](exact.md) covers comparison, division and
multiplication in the displayed order. Skip the factor operations for
identical references. Exhaustion is unsupported. Even a valid comparison
returns unsupported computation for numerical logarithms. Use the
specialist contract for an independently qualified numerical method.
