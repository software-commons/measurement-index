# Pair comparison controls before implementation

Baseline 085e574915276800467f16b2009213f9a1d5b0d1. Synthetic predictions from docs/exact.md (Scalar contract), docs/covariance.md (Calculation and limits), and static inspection of the local adapter. No execution or qualification. Assume valid pins, units and reasons, one unit with no edges, sorted input labels x,y,z, and a fully supplied linear row unless otherwise specified.

## Incomplete covariance

Take rows [b,c,0], [c,a,0], [0,0,?] where ? is missing with reason absent. Only (y,x) has all three operands. For reduced products A/B = ab and C/D = c², require AD ≥ CB. One multiplication per product in that order and one comparison consume three calls on the shared meter. A sign check, structural equality, or integer order after the comparison adds no call. Admission means status insufficient, gaps {"/covariance/z/z":"absent"}, evidence_status unverified, no output covariance. A contradiction raises DataError at /covariance with impossible covariance pair. Neither outcome asserts completability.

Let H = 2^4094, S = 2^2047, so S² = H. The first excluded magnitude is 4H. Calls include the failed dispatch.

| a | b | c | AD and CB or first failure | Corrected outcome | Calls |
|---|---|---|---|---|---|
| 4 | 9 | -5 | 36 and 25 | admit | 3 |
| 4 | 9 | -6 | 36 and 36 | admit | 3 |
| 4 | 9 | 7 | 36 and 49 | contradiction | 3 |
| 0 | 9 | 0 | 0 and 0 | admit | 3 |
| H−1 | 1 | 1/2 | 4H−4 and 1 | admit | 3 |
| H | 1 | 1/2 | AD = 4H | UnsupportedOperation integer-bits | 3 |
| 1/4 | 1 | S−1 | 1 and 4H−8S+4 | contradiction | 3 |
| 1/4 | 1 | S | 1 and CB = 4H | UnsupportedOperation integer-bits | 3 |
| S/3 | S/3 | −S/3 | AD = 9H despite equality | UnsupportedOperation integer-bits | 3 |
| H | 4 | 1 | ab numerator = 4H | UnsupportedOperation integer-bits | 1 |
| 1 | 1 | 2S | c² numerator = 4H | UnsupportedOperation integer-bits | 2 |

At baseline the first nine rows use only two calls. The three comparison overflows would respectively admit, report contradiction and admit. With only two calls remaining (used = 1,048,574), all first nine corrected cases instead exhaust scalar-steps before comparing, including before any comparison overflow. With exactly three remaining recover the table and end at 1,048,576. With zero or one remaining fail scalar-steps at the first or second product respectively for ordinary small inputs. Unit resolution costs count against the same ceiling.

Change only z,z to 1 and make x,z and z,x missing together. For all other entries 1, the order is (y,x), skip (z,x), (z,y), six calls total. Five remaining fail scalar-steps at the second comparison. Six suffice for insufficient with both mirror paths. If all off-diagonal entries are missing, no pair runs. A negative z,z, asymmetric availability, or a nonzero known coupling to a known zero variance fails the initial scan before any pair work, even if an earlier complete triple would overflow. Reordering object keys changes none of these predictions.

## Complete covariance

For [4,6], [6,9] the first pivot gives 6/4 = 3/2, delta 9, residual 0. This takes divide, multiply, subtract, then skips the zero pivot. Row [1,−1] yields [−2,−3] and variance 1, conditional and unverified, in 12 additional calls (15 total). With −6 mirrored instead the result is 25. With 7 mirrored the residual is −13/4, hence DataError negative pivot after three calls. With a missing coefficient, validation still executes before returning insufficient or raising that error. No extra pair comparison belongs on this path.

For rows [1,1,0], [1,1,1], [0,1,1], the first elimination leaves [0,1], [1,1] in the trailing upper triangle after five calls. Expect DataError nonzero coupling at zero pivot. For diagonal [0,1] with off-diagonal zero, validation costs zero and [1,−1] yields 1 in twelve calls.

## Quantity power

For a one-axis amount T with parameter in its own unit and literal rational exponent 1/1, output T and factor 1/1 give the same value (e.g. 7/3, also 0). Expect one static dimension multiplication and five reported evaluation steps (identity conversion multiply and add, power dispatch, accumulator multiply, rule factor multiply). A distinct declared type U with the same unit and role, or factor 2/1 with T, fails static validation with DataError identity power must preserve type and unit. A level is inadmissible even at exponent one. A nonintegral literal fails compilation. For exponent 2 and a compatible squared dimension with factor 1, 7/3 gives 49/9 in six evaluation steps. These predictions concern local typing and arithmetic only.
