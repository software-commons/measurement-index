# MI-1 independent review of sampling and inference, question 08

Recorded UTC 2026-12-29T07:09:28.7040549Z by sampling_science on software-commons/measurement-index commit 5709f63b9b3465efcdf29cbf7d34c0212f660954.

- research/decisions/08.md SHA-256 0f809e7774acaad036112940195fcea54bb1056024a003619801880e0d57b716
- research/discovery/inference-scope.md SHA-256 ddbb65a76e44e9b8563382d0d813e39e08dab646ba3df9dc80463973e022bbb2
- research/discovery/survey.md SHA-256 dceb90ea9aa1981555c784c10046ececfe4abca318eb711ffb795b02e354ac3f

**Scope and bounded discovery accepted. Substantive closure and final challenge signoff blocked by a superseded premise.** The opening instruction to use revision 1 for each named premise includes limits-detectability. Disposition limits-detectability--2 supersedes claim revision 1. Specify revision 2 for that claim and retain revision 1 otherwise. The restriction to variance discrepancy and both risks survives the change. The dated PDF supports no calculation here. Independently recheck that binding on the corrected decision. Preserve this finding.

## Independent interpretation

I read the linked statements before the decision or discovery rationale. A single selection path of probability (1/2)(1/3) gives weight 6 and distinct adjustment factors 3/2 and 4/3 yield 12. A zero-probability stratum remains unresolved by such adjustments. For independent equal-variance draws the four-reading mean has variance v/4. Duplicating each of two draws instead gives v/2. The variance ratio depends on the outcome and correlation. Identical binary pairs and opposite pairs with fair marginals give strict improvement probabilities 0 and 1/2 and weak probabilities 1 and 1/2. Three marginal error bounds of .02 guarantee only .94 joint coverage by the sum bound. Zero inside a broad interval cannot demonstrate equivalence.

I subsequently checked the decision examples. The path gives 1/8 and weight 8. Weighted 30/4 differs from 10/2. Setting v to 1/4 gives 1/16 and 1/8 with ratio two. Two independent misses at rate 1/20 give union probability 1−(19/20)² = 39/400. Equal widths and true zero effects matter for selecting by absolute estimate. The two one-sided result requires the stated calibration and both rejections. A narrow interval [1/4,1/2] inside (−1,1) excludes zero but does not establish a separately calibrated difference test. Realised MAR does not imply everywhere MAR. Parameter separation and prior independence serve different results. Matching, stability to one perturbation and repeated readings supply no automatic identification, robustness or independent replication.

## Discovery and evidence

I checked the ten 08 search assignments against the sampling, design, limits, sensitivity, inference and summary investigations and their linked follow-ups. The UN and NRC citation passes and handbook and estimator work cover the P and S families. The supplemental survey guidance separates historical NHANES subsamples from present practice. The handbook union bound follows from indicators even without independent misses. The correction searches, scope exclusions and ranked follow-ups address contradictory assumptions, alternative methods and inaccessible copies for these restricted decisions. No additional controlling result was needed. Reopen for a numerical power rule, a fitted model, a contemporary survey or an actual coverage guarantee. Missing displays and disputed null labels preclude reliance on the variance calculation.

I reused the independent source executions. For all 30 supported revisions linked to 08 I checked research and review claim digests against local claim bytes, supported conclusions and presence of acquisition entries. The one additional linked revision was superseded as above. This is a synthesis review without new source acquisition.

## Implementation challenge

I read measurement/inference.py, docs/inference.md and tests/test_inference.py. All five tests passed with ../mi-env/Scripts/python.exe -B -m unittest discover -s tests -p test_inference.py. In separate probes I changed each of the 20 required pins individually. Every change invalidated all ten prior approvals and fresh approvals still yielded the exact mismatch. Omitting each of ten claims individually left insufficient evidence even with all available approvals. Plan provenance and review of actual content remain host obligations. Conditional applicability computes no statistical result. The adverse calculations and implementation challenges pass within that scope. No operation, downstream evidence, seal or publication approval is granted.
