# Independent MI-1 question 25 scope review

Reviewed 10128d3e59abd2a51712a2bbee2119f16dc9939e. UTC execution checkpoint 2026-12-29T08:29:03.3331667Z through report 2026-12-29T08:30:06.4875424Z. Local Codex reviewer /root/guard_scope. Concurrent changes to research/decision_basis.py excluded.

- research/decisions/25.md SHA-256 03a9cdca60e0bbcc1ded9cce7ab96ed409faf2f14548c863272f008db4bf9eb0
- research/discovery/guard.md SHA-256 03e743e385b918d80846e02ac20c837cc73b0e56f9b18a8776a9e40c380182b7

**Accept the bounded scientific decision and its local implementation. No blocking finding for this question.** This review reuses the independent SCES source assessments and supported dispositions for metrology-guard, metrology-fitness and composite-orientation r1. It supplies no new source verification or release approval.

Before reading the author decision I checked the three linked claims, contracts, docs/conformity.md, measurement/conformity.py and interval logic. Only the upper positive width convention follows from the guard claim. Fitness needs separate justification. The ceiling, equality treatment, consequences and authorization are supplied by the rule owner under this profile. Optimization direction cannot confer permission or establish user choice.

From the repository, ../mi-env/Scripts/python.exe -B -m unittest tests.test_conformity tests.test_guard passed all 11 tests. With the same interpreter I checked 80 intervals independently. For each ordered pair a < b drawn from 96 through 100, both endpoint flags and both rule flags, enumerate half steps x within the stated interval and test x + 2 against 100. This captures every outcome because 98 is an integer and every adjacent open span has a midpoint. All mixed sets withheld judgment and all homogeneous sets returned the expected Boolean. [97,99] mixes outcomes and (98,99] fails both conventions. With T = 0 and w = 1/3 the exact point −1/3 passed inclusive only. Uncertainty 2 above ceiling 1 withheld the result. Changing only the consequences pin blocked reuse of old approvals.

For x = 99 the move from width 0 to 2 at T = 100 removes a false acceptance at truth 101 and introduces a false rejection at truth 99. Nested acceptance regions justify the weak event inclusions for fixed inputs. No conditional error probability, preference or certification follows. The decision preserves those limits. Negative width and an unfamiliar rule are separately refused.

The original metrology search and corrections, guard backward, contrary and forward passes and referenced fitness and orientation work cover this question. Duplicate presentations add no independent evidence. The unavailable Eurachem guide is immaterial because the profile imports no rule from it. Stop discovery and substantive work on this scope under plan section 4. Reopen for a material contrary finding, invalid premise or changed rule. Independent operation coverage, protected approvals and release qualification remain separate gates.
