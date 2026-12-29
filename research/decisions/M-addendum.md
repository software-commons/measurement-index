# MI-1 independent recheck of missing control reporting

Codex execution matched_scope on software-commons/measurement-index commit 8c4e08a09c3a3059c369e4b0df4a5f2308c3e919. Probe completion 2026-12-29T08:32:40.3331274Z UTC. Retain the initial M review at 91e832640df2ecf60b96b7fdc86b5bfee3e8e897 and its adverse finding.

## SHA-256

- measurement/matched.py d0c36249b56b45c1b20a552ec71390f32b63385a0e590112167d2e896cb10da8
- tests/test_pair_order.py 54e17f6fd1a28df513f4221780bb518de09df1dc8d9cf4036320cd9a81b4ba73
- research/decisions/M.md 3f85b0e7da87aa69309acac4fa277af330f08a48a2688d6478c5f76c909588d6
- research/decisions/13.md a2e09544e283f527a80379f332207964be2b97313773c790400d75ab213f8eab
- research/decisions/I.md 35693c0ae0a4c77d41a3279420cf87a0b0d95bbafed4046acf579b330670478e

## Checks

From the repository, ../mi-env/Scripts/python.exe -B -m unittest tests.test_protocol tests.test_matched tests.test_pair_order tests.test_experimental_units tests.test_inference passed 23 tests.

I separately crossed deletion of either first arm with each subset of unknown site and task controls on its surviving row and with or without a changed second treatment block. All 16 cases passed via both assess and experimental_units.reconstruct with fresh affirmative warrants including independence. Both paths returned identical comparisons. The first pair retained exactly its surviving key in the reconstructed groups. Each reported the missing mate and exactly the unknown controls in key order. Eight cases withheld for insufficient evidence. The eight with a block mismatch retained that mismatch and rejected the comparison. None emitted contrasts, independent replication counts or effective sample sizes.

## Disposition

- **M passes** scope, discovery, substantive investigation and bounded implementation challenge. The recorded defect is resolved. A nonempty validated group with fewer than two distinct arms has exactly one member. Reading its null controls adds directly observable gaps without presuming anything about the missing arm. Reuse the initial premise and scientific assessments.
- **13 remains valid.** The change is confined to gap reporting after the missing mate already prevents success. The experimental controls, complete pair checks, mismatch warrants, stage protocol and conclusions about dependence are unchanged.
- **I remains valid.** Reuse the original partition assessment together with source-authority-scope-review.md for the seven-link revision verified against claim-links.psv. The reader and its grouping rules are unchanged. The extra diagnostics flow through the comparison without changing any partition or licensing independence.

No new scientific premise or further discovery required by this fix. This recheck grants no operation-wide closure, protected approval or publication authority.
