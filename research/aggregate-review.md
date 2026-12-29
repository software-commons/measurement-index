# Independent pre-seal join review

I reconstructed the join from the four original science tables and both series tables using Python CSV, JSON and SHA-256 without importing the join or assessment code. The canonical branch-decisions digest was `60c8ab8710dcdcd01f7bb4c78da7f24cfb9968c12e0191c5f62a5a5e94c85f57`.

| Family | Controls | Accept | Narrow |
|---|---:|---:|---:|
| Common | 49 | 48 | 1 |
| Coordinate | 84 | 77 | 7 |
| Sample | 80 | 72 | 8 |
| Scalar | 136 | 136 | 0 |
| Series | 224 | 217 | 7 |
| Total | 573 | 550 | 23 |

All control IDs, verdicts and reasons matched the assessments. The five report hashes, listed review file hashes, register and projection hashes, row hashes, family, receipt, origin, branch and operation links matched. Every retained role had a matching projected claim revision. All 70 proposals matched the register, including branch lists and premises. Records and supplemental digests matched the projection. Each of the six required branches occurs 70 times, with 56 direct and 14 supplemental conflict paths. The 573 controls occur once each. All 30 discrepancy entries survive unchanged. Selection and approval remain null.

## Scope of the decisions

The 22 narrowed domain rows remove 28 proposed label occurrences (12 sample, 9 coordinate, 7 series). The common supported rule separately loses predicate-conjunction. Two accepted common rows also lose roles by explicit projection rules in common_assessment.py. The supported filter drops authority-gaps for complete revisions. The rule counterexample drops guard-decisive and predicate-conjunction for a single revision threshold. A consumer that treats accept as permission to use every proposed role will overstate support. Resolve each assessment hash to the reviewed roles and restrictions, including for accepted rows.

## Series checks and limits

All 224 local series-report receipt hashes match the register. The complete local series-report.json digest starts with 1c1505c0, while the registered packet starts with 92b4a78e. These checks establish receipt correspondence only. I did not verify the complete registered packet against that local copy.

* G1, G2, G3 and G8 use t ≤ 2 within [1,3], equivalent there to [1,2]. Alternatives a and b pass throughout. For c the inputs 3, (1,2], 3 and [2,3] respectively give fail, pass, fail and unresolved. The bounded rows match. This reduction alone establishes no frontier ranking.
* I enumerated both completions of A from the requests. I2 stays empty with or without c. U2 stays {a,b,c} with or without b. The four distinct roster identities give rates 0 and 3/4. Only R and the universe are resolved for this use. check_share relies on output sets and does not itself verify the request roster or predicate derivation.
* R1 uses the local amount signature with x = 3, d = x + x = 6 and d + d = 12, matching the conditional output. Positive rescaling preserves this identity. The assessment records the restriction without independently recomputing R1. Repeated use gives no general authority to add quantities.

No operation approval or selection follows from these checks.

## Correction to the series packet comparison

I verified the full canonical packet in `work/proposal-baseline/series.json`. Its file and canonical JSON SHA-256 both equal `92b4a78e5a08e381bb3c96c1fe6980c69f6aec61333944debd1e1dd1e6ddb52b`, matching the register, series assessment and control replay record. The earlier `work/series-report.json` differs in exactly one JSON value. The source digest for `research/claim-links.psv` changed from `78a9d275ce839df834ebf7d915a07492ff392d2b4d3b0734410fb31a96269b72` to `a8d558854d7d0b292eb281460dd6cc4b3522e7e0539e385b5b0202b0f2cd0437`, matching the checked-out file. The canonical receipt IDs exactly cover all 224 registered series controls. Every receipt is unchanged and its digest matches both the register and the aggregate. This resolves the earlier packet verification limitation.
