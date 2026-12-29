# Scoped scalar decisions

Accept the following conditional investigation findings for abs, add,
multiply, power, eq, lt, le, gt, ge, and, or, not and if. Apply the
[shared restrictions](operation-decisions.md) to every row. The
[scalar review](scalar-science.md) and its [case assignments](scalar-science.psv)
cover the original calculations. This group takes 119 controls for 13
operations and their 78 regular branches. Subtraction and division have
[elapsed](elapsed-decision.md) and [finite](finite-decision.md) decisions.

## Supported results and counterexamples

Use the [quantity permissions](decisions/05.md) before arithmetic. Let
N = 9007199254740992. N + 1 rounds to N in nearest-even binary64.
The [challenges](challenge-oracle.psv) require exact rational execution
within the declared limits.

| Operation | Conditional finding and failed inference |
|---|---|
| abs | For a positive scale a, abs(ax) = a abs(x). Preserve zero and the magnitude of the negative difference −13/17. Taking the magnitude of −(N + 1) must retain the final unit. No magnitude of a coordinate level follows. |
| add | With a common positive rescaling of aligned differences, both terms acquire the same factor. Opposites cancel. N plus one must increase by one. Two translated levels would introduce two offsets. Check disjoint or reconciled support before adding observations. |
| multiply | Multiplication carries factors a and b to ab on multiplicative scales. Retain −1/6 and the reduced 10/9. Multiplying N + 1 by 1/3 gives 3002399751580331. Do not apply this to shifted levels. |
| power | For fixed integer k the rescaling is a to power k wherever defined. Retain the sign for odd powers, 64/729 for the inverse example and one for −1 at both ±4096. Zero with positive exponent is zero. Zero with zero or negative exponent is undefined here. Squaring does not preserve order across signs. |
| eq | A common injection preserves equality. Identical Booleans match, opposite ones do not. (N + 1)/N differs from one even when rounded inputs tie. |
| lt | Shared strict increase preserves order. Equal inputs fail. −(N + 1) is below −N. |
| le | Equal inputs pass. 5/8 exceeds 3/5 and N + 1 exceeds N. A rounded tie would admit the latter. |
| gt | Equal inputs fail. N + 1 is strictly above N. Rounded equality loses the distinction. |
| ge | Equal inputs pass. −(N + 1) is below −N and fails the inclusive bound. |
| and | False in either operand forces false for both Boolean completions of a gap. Evaluate both operands and preserve diagnostics even for false with unknown. |
| or | True in either operand forces true. True with conflicting still records the conflict. Neither operation proves that a missing operand is known. |
| not | Complement exchanges true and false. A failed observation remains failed because the complement is not determined. |
| if | Type check both alternatives. Visit only the selected alternative, preserving its value or gap. Unknown or conflicting guards withhold selection, even with equal alternatives. The true example returns −5/8 without visiting the conflicting alternative. |

## Other branches for each operation

- **Missing and conflict.** Preserve visited gaps and the reader's
  ordering in the [original predictions](scalar-oracle.psv). Arithmetic
  and comparisons needing an unresolved operand withhold a number or
  truth value. Boolean absorption and unvisited alternatives are limited
  to the cases above. Do not impute zero, false or a probability.
- **Malformed and unsupported.** For all 13 arity cases reject the
  empty argument list with DataError. There is no retained claim role.
  For all 13 future-type cases require UnsupportedOperation. Preserve
  the [26 class-only findings](../docs/scalar-diagnostics.md). Keep both
  the reported object and the originally predicted inspection location.
- **Unauthorized.** Each synthetic historical grant covers its original
  operation and input only. Withhold at changed input and failed final
  check. Never issue a fresh result from historical authorization.
