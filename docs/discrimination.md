# Discrimination of bounded scores (development)

Use [the schema](../schemas/domain/discrimination.schema.json) and measurement.discrimination.assess with canonical Commons Engine bytes, expected request digest and host decisions. This adapter checks a downstream interval criterion for the difference of two arithmetic means on one bounded scale. It does not estimate power, fit distributions, construct intervals, test for departure from zero or choose what matters to a consumer.

## Inputs and meaning

The two summaries have distinct observation identities. Left minus right defines the contrast. Target change is the positive magnitude the design should distinguish. Domain evidence justifies separate lower and upper equivalence margins in the same units. Keep user preferences outside this check. Instrument discrimination, power of a study and numerical stability of a calculation are distinct questions.

For a score range [a,b], floor fraction f and ceiling fraction c, the remaining fraction r = 1−f−c has scores strictly between a and b. Its mean contribution lies strictly between ra and rb when r is positive. Adding fa + cb gives the limiting means a + c(b−a) and b − f(b−a). If r is zero the reported mean must match both limits.

For uniform-step, the resolution is the grid spacing h. Require a whole number of steps from a to b. Move each limiting mean inward by rh and include equality at the new limits. Thus a two-point scale can have an intermediate mean but cannot have interior observations. For nominal-limit the resolution describes the instrument's ability to distinguish changes without asserting score spacing. These checks are necessary conditions. The host still verifies support, individual readings, weights and the actual distribution. Score spacing alone cannot establish the precision of a mean.

The finite closed confidence interval must contain the estimate and have confidence level 1−2α for the stated one-sided α. Both endpoints must fall strictly inside the open equivalence margins. The margins straddle zero and lie inside the attainable contrast range. This conservative endpoint convention belongs to this profile. A confidence interval expresses procedural uncertainty. Use only the numerical containment operation from the interval adapter. No certainty claim about the unknown parameter follows. Use a missing record with a reason when no interval is available. Other methods and estimands need their own qualified interpretations.

## External decisions

Look up binding(request digest, premise) against current independently verified evidence. Never take these decisions from the input package. A changed request needs fresh bindings. Recheck expiry, withdrawals, authority, permissions and scope at use time.

| Premise | Required evidence |
| --- | --- |
| observations | Both group records, distribution, variability, endpoint fractions and mean computations |
| compatibility | Common target, unit, population, scale, direction, protocol and approved comparison |
| design-support | Assignment and inference units, sample structure, dependence, selection, model and design |
| instrument-range | Calibration, resolution, score support, saturation, detection limits and applicability to these subjects |
| discrimination | Adequacy for the stated target change under these conditions, including relevant power or precision evidence |
| margin-justification | Domain basis for both margins and their timing, independent of observed convenience |
| interval-calibration | Analysis, error rate, uncertainty, multiplicity, assumptions and applicability of this criterion |
| precision | Adequacy of precision for this comparison |
| analysis-scope | Exact method, purpose, prospective or retrospective origin, selection and reuse limitations |

The pinned precision record binds power or precision evidence including calculation method, assumptions, timing, limitations and relevant design. An excluded discrimination or precision premise means affirmative evidence of inadequate sensitivity. Use unresolved for absent evidence. Missing origin prevents inference. Retrospective conclusions retain their origin and require explicit review for that use.

The reader reports an observed tie or difference only with approved observations and compatibility. A rejected required premise outside sensitivity or precision invalidates the comparison. Unsupported interpretation takes precedence over missing evidence after exclusions. With all nine approvals and known origin, full containment supports equivalence within the declared margins. A failed containment check alone is inconclusive for this question. Do not infer a meaningful difference. Two perfect observed scores without adequate analysis support only an observed tie.

In the [synthetic example](../research/discrimination_example.py) a contrast of 2 has supplied interval [1,3] inside (−5,5). A nonzero observed difference is consistent with the specified equivalence criterion. An interval [9,11] for a contrast of 10 misses both margin points and still fails containment. See the [evidence limits](../research/discovery/sensitivity.md). This development example confers no scientific approval.
