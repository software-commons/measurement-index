# Independent MI-1 review of question 07

Recorded UTC 2026-12-29T07:02:12.2800463Z at software-commons/measurement-index commit 70338bab634a02ea9b5588de8b59644ee2d51547. Separate execution distribution_science.

- research/decisions/07.md SHA-256 f75d786189cd68e70140521144b7e910086992562021947df834d1722646d60f
- research/discovery/distribution.md SHA-256 e4b5f67847541bcaa467a1f58600067efad71c1b7308b6c9c2dbd303b51cb2c4

**Disposition. Accept scope, discovery, substance and challenge for finite descriptive question 07. No blocking finding within this boundary.** This assessment reuses source reviews and grants no operation, reference, publication or seal approval.

## Independent interpretation

Before the decision and discovery rationale I read the linked statements, including the rank-tail revision 2 derivation in its record. I used exact lower and upper cumulative counts to obtain the two extremes of the admissible quantile interval. Its lower end implements inverse selection and its midpoint implements jump averaging. With multiplicity retained, the first crossing has strictly fewer than np observations below and at least np at or below. Strict increase preserves this order. It need not preserve arithmetic spacing.

On 1,1,7,10 at one half I got 1,4,4 in inverse, jump and end-knot order. Squaring the observations produces 1,25,25 instead of the coordinate squares 1,16,16. At one quarter all three original values are 1 and two readings lie at or below rank one's value. On nineteen zeros and 20 the 95th percentile results are 0,10,1. The linear grid traverses 1/20 of the last interval. Combining (0,2) or (0,9) with (5,8) keeps each group size and inverse half quantile fixed. The pooled inverse changes from 2 to 5 while the average group inverse remains 5/2. These are inverse half quantiles, distinct from central-pair medians.

## Scope and discovery

The assigned statistic and quantile searches in search.psv reconcile through summaries.md, summary-pass.md, quantile-challenges.md and distribution.md. The 18 handbook hits and 20 OpenAlex entries include duplicates and five separately disposed estimator leads. I credit the backward handbook links to the original definitions and outlier bibliography, and forward family checks via the R manual and tracer lead. The failed Parzen text lookup and inaccessible tracer full text supply no substantive support. The tracer citation concerns another handbook section. The handbook change check, author corrections, rival grids, inference proposals, outlier deletion alternative and ties challenge address material contrary cases. No excluded lead controls these finite rules. This suffices at the charter's family level. No ranking of estimators or automatic exclusion policy follows.

I checked dispositions for all 21 linked revisions. Four original rank claims are superseded. For each of the 17 supported independently reviewed revisions both verification files contain the exact claim byte digest. The joint comparison shares the original paper's authority. I reused unchanged reviews without fresh external source acquisition.

## Substance and implementation

For 0,1,1,10 the centered values are −3,−2,−2,7. Squares sum to 66 and cubes to 300, giving empirical moments 33/2 and 75. The quartile gaps 1,5,5/2 depend on estimator. A flagged extreme still contributes 49/4 to the variance. Position contrasts 5 and 0 survive identical multisets as distinct evidence of ordering. Four zeros have positive probability under either proposed law while their inverse population 99th percentiles are 0 and 100. No stability, population law or general skew ordering follows.

I compared docs/sample.md and measurement/sample.py with the challenges. Structural grain rejection blocks even size-weighted attempts to pool declared group quantiles. Mislabeling a group as an individual remains a provenance issue for qualification. Missing observations block a positive numerical summary. The ordinal restriction, local endpoint and singleton choices, and separation of original order from deterministic tie IDs are appropriate. Moments and population comparisons here are demonstrations only.

Using ../mi-env/Scripts/python.exe -B -m unittest tests.test_distribution tests.test_sample tests.test_sample_controls passed 18 tests. Another 1,086 exact checks passed through the sample reader using the test document helpers. For each sorted multiset of 2 through 5 elements from {0,2,9}, I checked every p=j/(2n) strictly inside the unit interval for all three rules. The first two oracles used opposite cumulative counts as above. The third added successive gaps to the minimum, each multiplied by (n−1)p minus its zero-based gap index clipped to [0,1]. No release or wider branch coverage is inferred.
