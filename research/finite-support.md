# Conditional review of six finite reference calculations

The finite_support execution inspected Measurement Index at
`b73dfc44c84981cf19ebbe335d4d83d860e7354e` on 2026-12-29 UTC.
I read the pinned SCES standard and Codex protocol at
`ab26f278422772f2d9e5d4dd016407d14372a710`, checked the CI and adoption
pins and confirmed the validator policy digest. I checked the SCIRS 2.0,
interpretation, action evidence and review requirements at
`efaa64cf272f219f03ea78433f0db3d05182d8a3`.

I inspected the third inspection archive at SHA-256
`815480e1575182a2faea5ac686ca72d2594d56774e7a47d860dddf80f2cf898b`,
excluding duration from this exercise. Each of the six embedded
definition digests matched the definition bytes. All 31 cited claim file
digests matched local records and the identity triples exhausted the six
families in research/reference-science.psv. The 18 changed use texts
matched their narrower decisions. The other 13 use texts and all
operational fields matched the corresponding prior declarations in
registry/candidates/reference. Preserve the scope limits in
research/reference-science.md. Household frame examples cannot prove
closure, clock choices cannot establish risk, and standards for tests
cannot validate a particular rubric. No source authority is renewed by
checking the files.

## Independent calculation

I had inherited context and saw the historical predictions. This was
a separate recalculation, with no blindness claim. I inspected the
original measurement/population.py, exposure.py, sample.py and
judgment.py. I used research/reference_inputs.py for the input records
and Python sets, Fraction, exact ranks and category equality for the
answers. I did not use the proposed adapter or generic reader results
to derive them. My first calculation assumed every population row was
a predicate and stopped on a missing included field. I corrected the
harness to intersect the eligible predicate with the frame after
checking foreign members. All 32 recomputations agreed with
research/reference-predictions.psv. Values below are conditional on
the assumed inputs.

| Reference | Recalculation in case order |
|---|---|
| Eligible count 3 | c1 gives 2 for a and c. c2 gives 1 for x despite two reports. c3 gives 0 for a closed empty frame. c4 is insufficient with open enumeration. c5 rejects foreign b before intersection. |
| Proportion 3 | p1 gives 2/4 = 1/2, p2 gives 1/3, p3 is undefined at 0/0, p4 rejects foreign numerator b even though the sizes both equal one. In p5 one of two is confirmed with b pending. The possible shares are 1/2 and 1, so withhold a point. |
| Exposure rate 3 | I split intervals at sorted unique boundaries and counted covered cells once per subject. e1 gives 3/4, e2 gives 2 divided by (2 + 3/2) = 4/7. e3 rejects an event at the excluded end. e4 is undefined at zero exposure. e5 is insufficient with incomplete capture. |
| Sample mean 4 | m1 gives (1 + 1 + 9)/3 = 11/3 s. m2 gives (1 + 4)/2 = 5/2 cents. m3 is undefined on the empty sample, m4 insufficient without the second reading, m5 invalid because ID a repeats. |
| Empirical quantile 3 | Sort by value then ID and select max(1, ceiling of np). q1 selects rank 3, c, value 3 in order d,b,c,a. q2 and q3 select rank 1, b, value 4. q4 selects rank 3, a, value 7. q5 is undefined, q6 insufficient and q7 invalid for p = 2 even on a singleton. |
| Ordered judgment 2 | Score the target only. j1 gives mid and j2 low. j3 retains low versus high conflict even with C unobserved. j4 gives insufficient because C is unobserved without any disagreement. j5 rejects other. These are distinct from comparison outcomes against the control. |

## Additional discriminating cases

These are predictions for the implementation review.

- **Frame and grain.** If a single event produces rows x and y, their
  count can be two at row grain or one at event grain. Require a pinned
  identity rule and reconciliation before claiming an event count. The
  generic population reader checks the opportunity labels but does not
  establish that the labels identify different real events. Open
  enumeration with no listed IDs still gives insufficient. Reject
  duplicate IDs in an already reconciled set. Retain separate reports
  about the same opportunity without inferring independence.
- **Containment.** A confirmed numerator b with denominator b pending
  is unsettled. With denominator b definitely excluded it is invalid,
  even if another ID is pending. Retain confirmed counts, pending IDs
  and closure separately. A zero count of confirmed members does not
  settle a pending denominator. Require the intended predicate and
  estimand, including common grain and capture window.
- **Exposure.** Adding an identical event copy to e2 leaves 4/7.
  Changing only the subject on that duplicate creates conflicting
  identity. Moving B's event to time 7/4 fails because only A is at risk
  there. Adding the subjects' overlapping support remains necessary.
  Declaring exposure 2 instead of 7/2 is invalid. Two distinct events
  in one subject-hour yield 2 per subject-hour. The upper bound of a
  proportion does not apply.
- **Mean.** Retain distinct eligible identities with equal coordinates.
  Reject a weighted or grouped procedure as a substitution for this
  reference. Observations 0 and 6,6 have pooled mean 4 even though
  their two group means average to 3. Check interval or ratio scale,
  common quantity, truly aligned unit, closed membership and justified
  equal weights. A common unit label cannot establish the actual unit
  of a previously collected reading.
- **Quantile.** Enforce individual grain, interval or ratio scale and
  inverse-empirical selection. The generic reader permits ordinal-code
  for inverse selection, a wider domain than this reference. Reject
  alternate estimators even if values happen to agree. For 1 and 9
  at half the inverse returns 1 whereas a jump average returns 5.
  Reversing the input list for two equal values with IDs a and b
  must preserve contributor a at half. If either required reading
  is unavailable, withhold the exact value under this complete-input
  rule even when special reasoning might bound it.
- **Panel.** Resolve roster identities, unique ordered codes, anchors,
  language, population, administration, intended use and the validity
  evidence independently. A nominal rubric or a second use with a
  different administration cannot establish this judgment. A rating
  helper can retain a unanimous category alongside scope mismatches.
  Withhold a conclusion in that case. Preserve every rating and gap,
  including the distinction between an absent slot expanded as
  unobserved and an explicit unavailable response. A relabeling of low,
  mid, high by positions 1,2,99 need not change order or unanimity.
  It changes code distances, so do not report a numerical average.

Bind each assessment to the exact reference, input population, method,
evidence and host finding. Resolve support bytes and reject changed
identities. Missing evidence cannot produce a qualified result.
Applicability and scientific adequacy require separate judgment even
when all digests match. This review addresses conditional calculations
and named boundaries only. It does not qualify actual observations,
instruments, external assertions, or a protected release.
