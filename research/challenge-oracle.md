# Prospective development challenges

These 25 synthetic predictions use Measurement revision
`cf291b37efffb1d409a82a4212548f7af0d69c51`. I used the expression,
exact arithmetic and finite sample profiles, the sample schema, and the
two existing scalar and sample reviews and answer sheets. I did not inspect
implementation or tests or run the cases. These predictions establish no
scientific permission, publication qualification or observed reader behavior.

## Scalar cases

Use the argument and result notation in `research/scalar-oracle.psv`.
The additional token `~B` denotes a Boolean parameter with status `failed`
and reason `observation failed`. The result `~0` propagates that status and
reason from argument zero, without a value. Likewise `!0` propagates
`conflicting`. Each flat call costs one dispatch. Visit the root and then
each argument in order except for the conditional, which visits only the
guard after the root. Keep every visited gap, including the second argument
of both conjunction and disjunction even when the value is known. A value
comparison alone cannot detect those two short-circuit errors.

For the rounding challenges, put N = 2^53. The midpoint N+1 between N
and N+2 rounds to N under binary64 nearest-even rounding. Dividing by N
gives the corresponding midpoint above one. Exact comparisons preserve
the unit difference and reversing signs reverses order. All intermediate
products fit the profile. Rounding is the challenged shortcut only.

## Sample cases

Expand the named row of `research/sample-oracle.psv` with IDs a, b, c,
and so on as in the sample review. Apply one change and recompute the
canonical request digest before submission. Keep all other fields and
the applicable unit system fixed.

| Token | Change |
| --- | --- |
| duplicate-a | Append string `a` to the eligible array. |
| duplicate-b | Append string `b` to the eligible array. Keep one reading for b. |
| closed-string | Replace Boolean `closed` with JSON string `"true"`. |
| extra-z | Add a values entry for z with rational zero over one. Leave eligibility unchanged. |
| empty-id | Rename a to the empty string in both eligible and values, retaining its reading. |
| future-profile | Set profile to `measurement/sample/999`. |
| future-grain | Set grain to `future-grain`. |

Expect DataError for `invalid` and UnsupportedOperation for `unsupported`,
with no summary in either case. Duplicate membership challenges target
silent repair and double counting. Their actual predicted refusal class is
the same as for malformed requests. Count has no grain field. The unknown
profile prediction assumes the reader distinguishes unsupported editions
from malformed known documents at dispatch. The sample profile explicitly
addresses unfamiliar grains but leaves that edition distinction less explicit.
