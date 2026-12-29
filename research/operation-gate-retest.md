# Bounded successor retest

2026-12-29 09:48 UTC. Measurement Index 7728a6c07041c6e0d3a636fedcb0398c0e5104c9 verified before and after execution. Both findings from operation-gate-review.md at f535391a50420bedddfa9b93f351e4a9a250a6c3 are resolved within the tested scope.

I inspected the changes to both readers and tests. Each reader now snapshots the flat reference and samples decision time between prior inspection and renewed receipt checks. Using ../mi-env/Scripts/python.exe -B and temporary synthetic products, I patched Engine and both readers to share a single advancing UTC clock. I first measured the number of current-time reads in a valid call, then repeated each call with the clock reaching receipt expiry at every possible read in turn. Scientific decisions extended beyond receipt expiry.

- Operation finish with 12:00 expiry and 13:00 decision end on 2026-01-01 was active at 11:59:59. All 22 of 22 crossing positions yielded withheld with a validity detail, including the previous counterexample at read 22.
- Quantity reviewed_derive with expiry 9999-01-01T00:00:00Z and decision end 9999-02-01T00:00:00Z returned reviewed-use one second before expiry. All 17 of 17 crossing positions raised DataError for validity without returning a calculation.
- After the successful controls I mutated both revision and SHA-256 in place on the corresponding host reader. Both prior scope digests still matched the encoded scopes. Both fresh checks reported different-scope.

Separate bounded unittest discovery runs passed test_admission.py (6 tests including the 36 oracle rows) and test_quantity_access.py (8 tests). No full suite, campaign, holdout, live authorization, qualification or publication review. This result covers the sampled instants. The host still controls freshness and synchronization through actual result release.
