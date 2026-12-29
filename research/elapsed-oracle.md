# Independent duration challenges

On 2026-12-29 UTC the elapsed_oracle subtask checked the third inspection
archive at SHA-256
`815480e1575182a2faea5ac686ca72d2594d56774e7a47d860dddf80f2cf898b`.
The duration body digest was
`b8e7786f47d2d66cfe4232c0653a3e616b555ca5334a870f9641e5217fd89e64`.
The embedded reference/duration revision 3 definition digest was
`8420454265867be01210dc3a8bbb6fc43e9c0428cce1aea7970348d3cfd0f554`.
All six claim digests matched the local records at the stated revisions.
This check addresses arithmetic and the limits of reuse only.

I read the pinned SCES standard and protocol at
ab26f278422772f2d9e5d4dd016407d14372a710 and checked the adoption, CI
and validator policy pins. I read SCIRS 2.0, the action evidence and
review requirements and common interpretation at
efaa64cf272f219f03ea78433f0db3d05182d8a3. I had earlier project context,
including legacy examples and the historical d6 dispute. I used no new
elapsed implementation or its outputs to form these expectations.

## Arithmetic and assumptions

Use a synthetic monotonic common time axis T in milliseconds. The
coordinates X and Y have shifted origins. For a reading x in X use
T = (x − 3)/2. For y in Y use T = y/4 + 2. T maps to itself. Z has
the same time kind, dimension and basis but no conversion path to T.
The two affine bridges are assumed independently established except
where the table specifies otherwise. No clock was sampled.

Take the difference of converted levels, closing minus opening, once.
Preserve its difference type. Apply no offset to that difference. I
recomputed the entries using Python fractions.Fraction on each reading
and positive slope, evaluating both maps separately before subtraction.
All numbers below are exact. A letter names the source coordinate.
The word bound designates a right censor with verified monitoring
through that instant, a closing event not yet seen and known continued
exposure. Assume a verified pair of the same subject under one protocol
and compatible clock semantics unless a row changes an assumption.

| Case | Opening | Closing or censor | Converted pair in T | Expected result and reason |
|---|---|---|---|---|
| A | 13 X | 213 X | 5, 105 | 100. The common offset cancels. |
| B | 13 X | 32 Y | 5, 10 | 5. Both origins must be corrected. |
| C | 213 X | 106 T | 105, 106 | 1. Raw numerical order would reject a valid pair. |
| D | 100 T | 13 X | 100, 5 | Invalid. The signed diagnostic is −95. Never take its magnitude as elapsed time. |
| E | 13 X | 13 X | 5, 5 | Recorded 0. Physical equality remains unproved. |
| F | 4 X | 1 Y | 1/2, 9/4 | 7/4. No integer rounding. |
| G | 9 Y | 13/3 T | 17/4, 13/3 | 1/12. Preserve nonintegral source and result. |
| H | −1 X | 0 T | −2, 0 | 2. Negative coordinate levels alone do not reverse chronology. |
| I | 13 X | bound 32 Y | 5, 10 | Insufficient for an exact span. Retain lower bound 5 only. |
| J | 13 X | bound 13 X | 5, 5 | Insufficient. Retain lower bound 0, distinct from E. |
| K | 100 T | bound 13 X | 100, 5 | Invalid censor chronology. No bound. |
| L | 13 X | 32 Z | 5, unresolved | Insufficient. No evidence for a path. Equal dimensionality is inadequate. |
| M | 13 X | 32 Y | unusable | Confirmed failure of alignment is invalid. The hypothetical difference in B cannot repair that failure. |
| N | 13 X | 32 Y | unresolved | Unknown alignment is insufficient. No zero or bound follows. |
| O | 13 X | unobserved | 5, unresolved | Insufficient. Without evidence of continued monitoring, supply no measured censor bound. |
| P | 13 X | 32 Y | unusable | Known wrong event pairing is invalid even when both conversions exist. |

## Scope and counterexamples

I reopened timing-origin, timing-events and timing-resolution, each at
revision 1, and their timing-procedure-1 model at SHA-256
`a7b7630a79c66a0668e35a97d9b7abaa14a0f3bf1bf0bda77ad81dbe4e9c0743`.
I also checked scalar-additive revision 1 and the additive model in
scalar-1 at SHA-256
`c63ae9df993e4396602b6a9e936c6dd6da5188ced6eea4184be26682fab7de2f`.
The scalar result concerns aligned levels. It supplies a mathematical
check only and does not extend the reference's six bindings.

- In A, changing only the recoded closing offset from 3 to 5 yields
  215 X if the old encoding is still assumed. Naive decoding yields
  106 and span 101. If the new encoding is independently known, its
  own inverse gives (215 − 5)/2 = 105 and the span is 100. Distinguish
  independently corrected origins from an uncorrected alignment error.
- On T trace (5,45,105,145), first-to-third and second-to-fourth
  both give 100. Replace 145 by 146 and only the second span becomes
  101. The choice of events is part of the method.
- With ideal unit floor steps in T, times 5 + 1/4 and 5 + 3/4 give
  identical recorded levels 5 and span zero despite separation 1/2.
  This supplies no bound for an unspecified real instrument.
- In historical d6 the explicit negative alignment finding defeats a
  required condition. I support invalid for that case. Retain the
  earlier insufficient prediction in the disagreement record. Reserve
  insufficient for a missing or unsettled finding, as in N. A missing
  end by itself supplies no proof of a timeout or right censor.

The censor fixtures concern indicated coordinates. They do not infer a
physical error model or a censoring distribution. No cross-method
comparison, effort estimate, calibration finding, external authority
renewal, operational grant or protected qualification follows. Reassess
after any change of premise, definition, scope, method or bridge.
