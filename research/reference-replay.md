# Replaying seven candidate definitions

Use the [pinned environment](../docs/governance.md). Run
`python -B -m research.reference_replay ../sces` from the repository
root. Retain stdout as bytes with exit code, checkout, environment and
policy pins. Compare the SHA-256 of those bytes. Run
`python -B -m unittest tests.test_reference_replay` for additional
retention and mutation checks. Discard partial output on an exception.
A nonzero exit or nonempty failed list prevents accepting this replay.

## Scope

The [independent sheet](reference-predictions.psv) uses the candidate
texts, the collection brief and synthetic case descriptions. The predictor
had no implementation, prior worked answers or test outputs. Commit
`1c0c64df5263c5e9c8e9faf3386b9c15a43c1462` preserves the predictions
and inputs before the first run. Preserve the original
[revision one exercises](reference-cases.md) separately.

Cases assume complete frames, verified common units, valid methods and
aligned conditions except where challenged. These are stipulations for
arithmetic and response tests. Synthetic pins identify local labels.
They do not attest actual observations or scientific validity. The harness
dispatches fixed cases to existing functions. It cannot interpret arbitrary
prose or demonstrate automatic execution of new domain definitions.

| IDs | Conditional assumptions and tests |
| --- | --- |
| d1–d6 | A paired request in milliseconds and a suspend-inclusive task in seconds. The harness checks stipulated alignment and order, converts each coordinate and subtracts. A known mismatch rejects the pair. Unknown alignment withholds a result in a separate test. Recorded zero permits a positive physical span. A missing end with right censoring retains the lower bound. |
| c1–c5 | Eligible requests and scored items. The predicate supplies eligibility. Two rows for one zero score are already reconciled to one opportunity. Test intersection and count, closed empty versus open membership, and a foreign ID. |
| p1–p5 | Successful requests and retained requirements. Inspect both counts, inclusion by identity, the empty denominator and pending membership. |
| e1–e5 | Transactions per service-hour and events per device-day. Use half-open intervals, union within subject, sum across subjects, and inspect exposure and supported counts. Include an excluded endpoint, zero exposure and incomplete capture. |
| m1–m5 | Individual durations in seconds and amounts in one currency in cents. Preserve equal readings with different IDs, numerator and denominator. Challenge empty, missing and repeated IDs. |
| q1–q7 | Durations and amounts under inverse empirical selection. Check rank, contributor ID on ties, zero interpolation, both endpoints, missingness, empty sample and excessive probability. |
| j1–j5 | Unanimous usability and inspection panels. Read the target side of an equality comparison with a fixed control panel. Retain observed codes, missing slots and conflict even if the overall comparison has insufficient evidence. Reject an unanchored code. |

## Interpreting results

A predicted known value maps to a conditional value under the stipulated
inputs. Check exact rationals or a code, without tolerance. The other
predictions forbid a result value. Diagnostic paths were recorded by
the developer after the first execution. They are regression checks,
not independent predictions. Read the raw requests and intermediate
results alongside the sheet. A matching scalar cannot establish that
the right observation was selected.

The independent verifier reproduced the initial report at
`9545a50eb47e29c23b36415bd6afbfa9ea38e2fb` twice with SHA-256
`d464b8bef68feff109bc9e2f9746f9d22c39a85247fa3e6297204555585f7cd4`.
All 38 results matched, including 18 conditional values, eight invalid
requests, seven insufficient cases, four undefined and one conflict.
The verifier checked diagnostics, definition and request digests, the
censor bound, tie selection, repeated observation and missing rater.

The ledger also identified a missing direct citation in the initial
sample-mean candidate. Revision two adds summary-mean revision one for
the attributed sum-per-point definition. The attribution does not choose
a frame, license an inference or justify equal weights. It leaves every
mathematical input and expectation intact. The direct-link test checks
the current proposed bindings. Reassess new leads before changing the
candidate. Source verification and edition checks alone cannot prove
that each branch is scientifically supported. Field-level applicability,
independent qualification and publication decisions remain open.

At `d42a3dfbf31d1007946be0b6b81984425f5257d1` the independent verifier
restored the old definition and collection pin in memory and reproduced
the earlier digest. The revised report SHA-256 was
`24821b0b9c24f36851b4f982f4c9c77f2961446515c6832843ade5d6d1d6c583`.
Only the mean revision, digest, evidence list, checked premises and five
case definition digests changed. All requests, predictions, results and
matches were identical. The revised inventory checks 30 links to 23
distinct claim revisions.

## Finite calculation models

At `e07ef70a358c50963b70a01117a63a7c41ed856c` four candidates gained
additional evidence. See the [models](../sces/artifacts/methods/finite-support-1.md)
and [independent proofs and enumeration](../sces/artifacts/reproductions/finite-1.md).
The terminology premise concerns measurement procedures. The mathematics
depends on the stated local assumptions. Survey, platform and cost
examples supply contextual limits only.

| Candidate | Evidence use | Limits |
| --- | --- | --- |
| Eligible count r2 | Distinct IDs survive duplicate reports. | The procedure assumes reconciliation. It cannot infer whether two records identify the same event. |
| Proportion r2 | Count distinct IDs on both sides and test containment. | The numeric range cannot validate membership. Empty eligibility gives no unique quotient. |
| Exposure rate r2 | Count distinct enrolled events. Union time within subjects before summing across subjects. | Verify clocks, event coverage, at-risk boundaries and the intended denominator separately. A shared time window does not merge distinct subjects. |
| Sample mean r3 | The equal-weight center transforms under a common permitted affine recoding. | Fix membership and multiplicity. Validate weighting and scale permissions separately. |

Run `python -B -m unittest tests.test_finite_support` for product checks
on the models. The revised report has SHA-256
`a9e54a9f750e2e5e4b3aa42b83980a46f5d2029715b559e3689ae4fd6fbaeb7e`.
Restoring only prior revisions, digests, evidence, checked premises
and case definition pins reproduced the earlier report digest. The
original inputs, outcomes and predictions are unchanged. The new
inventory has 37 links to 28 distinct claim revisions.
The independent verifier reproduced both digests and checked the seven
new evidence assignments. Twenty case definition pins changed.
