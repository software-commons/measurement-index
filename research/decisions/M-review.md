# MI-1 independent review of M

Execution matched_scope, recorded 2026-12-29T08:31:40.4464584Z UTC, software-commons/measurement-index commit 91e832640df2ecf60b96b7fdc86b5bfee3e8e897.

- research/decisions/M.md SHA-256 3f85b0e7da87aa69309acac4fa277af330f08a48a2688d6478c5f76c909588d6
- tests/test_pair_order.py SHA-256 7d5aab42462d14f6d14b81f8271f332d32305ada6a37187764b5043578d99049

Scope, bounded discovery and scientific reasoning pass. Hold implementation challenge and overall closure for incomplete reporting of a known gap.

## Independent interpretation and reconstruction

I read the eight M-linked statements and docs/matched.md before the decision. Equal arm totals cannot establish natural correspondence. Within one block two controls can be assigned to two distinct tasks in two permutations, only one respecting both keys. Equal observed control values also permit a hidden binary cause of both assignment and outcomes. Two treatment-late pairs with readings (7,5) and (8,6) in treatment-first reporting order allow a common period increment of two and zero treatment effect. Neither the count of contrasts nor the match identifies an effect or independent replication.

After reading M I reconstructed its crossover with distinct baselines 10 and 20. Treatment then comparator yields 12 and 19. Comparator then treatment yields 20 and 25. The ordered differences −7 and +5 average −1. Reversing the period contribution cancels it in the mean, while only the first sequence contributes the residual with negative sign. This refutes automatic recovery under balanced order. Same-period equality, sequence permissions, and actual coding still require the declared controls and host decisions. No fitted correction follows.

## Discovery and premise reuse

The design, pair and causal assignments in search.psv are covered by design, experimental, inference and inference-scope logs and the family citation checks reviewed for 13 and 08. The handbook errata and incomplete-block follow-up and Yang correction and alternative-assumption work suffice for these attributions. Inaccessible crossover material is unnecessary for the algebraic counterexample. The independent longitudinal inquiry remains separate. I reused the existing source reviews and checked supported dispositions, both verification conclusions, claim byte hashes and acquisition entries for design-pair, design-block and design-balance revision 2 and inference-overlap and inference-assignment revision 1. Keep the earlier handbook revisions superseded. The earlier 08 finding about limits-detectability concerns a separate premise and 08 now specifies revision 2. This synthesis adds no source acquisition.

## Implementation challenge

From the repository, ../mi-env/Scripts/python.exe -B -m unittest tests.test_matched tests.test_pair_order passed 10 tests. In separate probes I varied all 16 supported or conflicting combinations of roster, assignment, matching and environment on a site mismatch with unresolved carryover. Only four affirmative warrants gave decisive exclusion. The other 15 withheld for insufficient evidence and none emitted contrasts.

One adverse case fails docs/matched.md's requirement to preserve all reasons and research/boundary.md's requirement to report other gaps. Starting with research.matched_example.example(), delete rows["first-treatment"] and set rows["first-comparator"]["controls"]["task"] to None. With fresh supported premises, tests.test_matched.check reports insufficient-evidence with only [["first","mate"]] in missing. Also changing rows["second-treatment"]["units"]["block"] to "other" gives invalid-comparison with the same omission. Both dispositions are correct. In measurement/matched.py the missing-mate branch skips the recorded unknown task. Its absence is independently observable without comparing values. Retain both gaps, test both outcomes and independently recheck that change. No additional literature is required for this defect. No seal, protected approval or publication assessment is granted.
