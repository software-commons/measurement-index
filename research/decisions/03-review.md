# Independent decision review · MI-1 question 03

Codex Desktop, GPT-6, independent subagent /root/scale_scope_assessment, execution 01a2c07e-18ca-71a0-a1ca-3e75c8513565. Active at 2026-12-29T06:30:43Z. Reviewed software-commons/measurement-index commit c5d2a17fcbc37cf002e2b14a7ee1271314578e64. Compared Git blob bytes to both working files and checked for differences in the tested implementation, tests, documentation, discovery and evidence paths. Concurrent research administration changes outside those paths are excluded.

| File | SHA-256 |
| --- | --- |
| research/decisions/03.md | 6deaf5f039ea64bc410cd54edfdacf549bf65d9e87ab07db154f3427e10d4e39 |
| research/discovery/scale-scope.md | 35916ecc3349dd1295af9119a05fffd0a55dafad423c3086d324c4117b9c3891 |

**Pass for question 03 on scope, discovery, substance and independent challenge.** No blocking defect found in this bounded decision. This judgment covers structural checks conditional on the stated inputs. It grants no operation qualification, protected approval, instrument validity or release authorization.

## Independent assessment

Before reading the decision and discovery rationale I isolated the 30 revision statements linked directly to 03, computed adverse examples with exact fractions and reopened the two passages most consequential for scope. I reused the existing separate source reviews. This execution adds a decision review only. The 26 selected claims use revision 2 for scale-interval, scale-ordinal, level-reference and rank-recoding, otherwise revision 1. For both research and review I checked the claim and trace hashes against local bytes, supported conclusions and all six dependency checks. The four earlier revisions remain excluded, including the earlier rank proof whose scope failed even though its computation held.

* [Mahadev, Pekeč and Roberts, S122 and S124–125](https://archive.dimacs.rutgers.edu/People/Staff/froberts/MeaningfulnessOfOptSolnsSchedulingOperResVol46-1998.pdf) distinguish positive images of particular weights from positivity on a whole domain. The subsequent remark cannot establish domain-wide positivity for the same affine formula. My map 2x − 7 sends 4 and 6 to 1 and 5 but sends 1 to −5. Both domain checks returned the expected opposite answers.
* [NIST SP 811 §8.7](https://www.nist.gov/pml/special-publication-811/nist-guide-si-chapter-8) gives a malformed power difference line which loses the half factor. The definition implies half ln(100) for a power ratio of 100, agreeing with ln(10) for the corresponding amplitude ratio 10. The implementation follows the definition. Note 2 requires initial clarity and notice of planned omission. It supplies no computational reference.
* Nominal relabeling preserves equivalence classes. Ordered recoding can reverse a comparison of means. On positive values, fourth powers take means of (1,4) and (3,3) from 2.5 versus 3 to 128.5 versus 81. The second sorted value of (4,1,3,3) moves from 3 to 81, preserving rank and ties. Strict and weak improvement still disagree on tied observations. No inference about method suitability or instrument performance follows.
* Translating 280 and 310 K preserves the difference 30 and yields midpoint 437/20 in Celsius, while the quotient changes from 28/31 to 137/737. The converted denominator vanishes at 273.15 K. A fixed zero kills the offset and a fixed unit then forces slope one. Arbitrary application anchors remain an explicit owner check outside the family predicate.
* On a cycle of 360 successive labels, 351 to 12 and its rotation 21 to 42 both advance 21 positions despite opposite signs of ordinary subtraction. This tests succession only. A declared fixed starting point rules out nonzero shifts. A partial order must preserve incomparability in both directions.

## Discovery and implementation

I reconciled the vocabulary, scale and invariance starting searches with vocabulary-comparison, scale-scope, representation, Stevens and the testing pass in orientation. The supplementary levels, translation and quantile challenge records preserve the relevant limits. The 20 invariance results include the purpose and stability objection, rival accounts of representation and the retrieval example and response. The unresolved full texts and catalogue volumes supply no required premise for the explicit finite and affine proofs. Aggregation stays with 05 and 06. The historical citation checks, contrary readings and correction searches suffice here. A proposed representation theorem, statistical recommendation or actual instrument transfer would require its own review.

From the repository I ran external interpreter ../mi-env/Scripts/python.exe -B -m unittest tests.test_levels tests.test_scales tests.test_representation. All 16 tests passed. I also exercised measurement/scales.py and measurement/levels.py using independent expected values with the test request builders.

* Four labels gave 24 nominal, one ordinal and four cyclic admissible permutations. The repository's three-label partial-order loop fixes a topological order. To cover every labeling I filtered all subsets of six directed off-diagonal pairs for transitivity, giving 19 strict orders. For every source, target and permutation I compared the actual answer with direct equality of the relabeled edge sets. All 2,166 checks passed.
* For left magnitude and reference 3/5 and 1/5, right 4/5 and 8/5, local ratios 3 and 1/2 reverse order after applying factor 8 to the right. Both units and both kinds gave aligned ratio 4 and order −1. The code withholds numerical logarithms and requires an understood basis. No power to field conversion follows from this test.

This completes the scoped scientific review under the plan's finite stopping conditions. Broader branch coverage, other questions and final approval remain separate.
Completion recorded at 2026-12-29T06:33:00Z.
