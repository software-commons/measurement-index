# Quantity rule evidence change review

Codex GPT-6 /root/rule_pin_review, 2026-12-29T09:52:17Z UTC. Pass for bounded carryover with renewed pins. Reviewed software-commons/measurement-index ef8f666ab64b45444dcbece20208f4f9292c2021 against 4968b92b1b3c35e17925ccf92f436571ad8b93f3. The checkout advanced during review to 472e68963a3eb5406660697ddc17ef5a646ec87d with only two additional quantity oracle files outside this review and the captured inputs.

Reviewed SHA-256 values

- measurement/method.py e3eb30a99f3e9c1368122dc075cba75396ea0be38f55d058cd1e548716cdf1a9
- docs/quantity-methods.md 1d705f0a5b1c6f002b95a78d3508ea7a25bb46d3d89ac70b39e579a38bcb155e
- tests/test_rule_pins.py 096214504b49feee957ec0f9ba232542eea8552cf849084ce6f7aece8c68e408

## Implementation and probes

I read AGENTS.md and docs/governance.md. The sole production insertion calls the existing consistent_pins after recursive inference checks each rule and exact rule coverage. The check uses the literal identifier and revision and runs before output validation or input evaluation. It leaves arithmetic, signatures, factors, conversions and evidence applicability unchanged. A multiply invalid request may now report a pin conflict first. Standalone derive loses the ability to return contradictory bindings. Quantity access already checked bindings with reader and package references. Reanalysis already checked returned bindings together with its references. The new rejection moves earlier in those paths. Other imports of unchanged helpers acquire no new validation.

I built an if with true branch x = 9 m and false branch abs(y) for y = 3 m, directly and through a named dependency. With matching pins each returned 9 and skipped the false operation at runtime. After changing only that rule's digest and recomputing the method digest, both truth settings in both constructions raised DataError at /pins for conflicting identity digest. Changing revision alone or identifier alone relative to the conflict restored 3 on the selected false branch. The committed composite test also exercises each rule position.

All 42 tests passed using ../mi-env/Scripts/python.exe -B -m unittest with tests.test_rule_pins, tests.test_method, tests.test_product, tests.test_quantity_access, tests.test_reanalysis, tests.test_composite, tests.test_pooling and tests.test_assignments.

## Decision and assignment impact

I reconstructed all 37 original decision fingerprints in memory by substituting the two base file digests in the research.decision_basis snapshots. All matched. Propagating revised fingerprints in premise order changed 31.

- Direct method inputs are 02 06 08 09 10 11 12 13 14 15 16 17 18 19 22 23 24 25 A D E H L M P R S V. Of these 06 15 R also bind the documentation. The new test was outside the existing lists.
- Additional inherited changes are B via 12 and 14, C via 19 and 22, and I via 08 12 13. Unchanged decisions are 01 03 04 05 07 20.

The 15 typed derivation requires a supporting rule per step. Consistent attribution strengthens that requirement without establishing scientific permission. The 06 member pooling argument and rank weight referral depend on group sizes, and R retains the same replay and provenance requirements. No reviewed calculation, challenge witness or search disposition needs conflicting identities. Evidence, exclusions, assumptions and review scope carry over.

I reconstructed both prior research.assignments group pins from the original parent bases. Comparing snapshots after renewal, only parent fingerprint values changed. This affects 12 of 13 challenges except gap/2 and 31 of 34 decided searches except unit, invariance and quantile. Both group pins must change on all 47 decided rows. The separate 06 referral remains relevant to invariance. Pending search/process and search/governance store no parent fingerprints and stay open, including the unresolved 21 premise. With the existing input lists alone I obtained these SHA-256 values

- gap e9be5af34c49895e8f582c6d43c15bb75f04aebd8c8aa06a6948563db2e081cb
- search 9071d998b9b144cb3635b658a521032f134ed23b0396d3b548fb961bdf1b5278

Including additional review or test files requires fresh computation. This assessment reuses prior independent reviews. It grants no new source verification, eligibility determination, operation qualification or release approval. Full validation, campaigns and holdouts were outside this review.
