# Independent bounded development review

Observed 2026-12-29 09:46 UTC on Windows, Measurement Index f535391a50420bedddfa9b93f351e4a9a250a6c3 against local main 3fccf7c6c7e9b23f4b15efc6f47b7c1449937702. Eight files differ. The quantity adapter adds a profile parameter to its existing decision check and retains its original default.

I reviewed AGENTS.md, governance, product, quantity access and operation admission documentation, the Python admission, inspection and shared decision paths, the example, tests and all 36 oracle expectations. I consulted local SCES ab26f278422772f2d9e5d4dd016407d14372a710 (Evidence Standard and Codex Research Protocol), policy efaa64cf272f219f03ea78433f0db3d05182d8a3 (SCIRS 2, Action Evidence, Interpretation and Action Review) and Engine a86b40ced8a6c064b47033a14bcfcbd16f16a35f (Approval and runtime finish). Adoption and CI reference the expected SCES version.

## Findings requiring attention

1. Receipt expiry can precede the reported current evaluation instant. In admission.admit the final _check runs before sampling evaluated_at. The common receipt validity interval excludes its end. Using request and grant with a 13:00 decision end and ordinary 12:00 receipt ends, I started at 11:59:59. A control finish made 22 now calls. With the same shared synthetic datetime class in commons_engine.package and measurement.admission I returned 11:59:59 for calls 1 through 21 and 12:00:00 for call 22. Finish returned active with evaluated_at 2026-01-01T12:00:00+00:00 and no issues. Expected withholding. This independently confirms the initial two-clock boundary probe. Bracket the decision instant with receipt checks and test the crossing inside finish. Host coordination at actual release remains necessary. The existing quantity blocked function has the same ordering by inspection.
2. The recorded scope borrows the host reader dictionary. After a successful admit, changing installed["derive"]["revision"] in place to 3 made digest(encode(start["scope"])) differ from start["scope_sha256"]. Snapshot the flat reference. The stored digest still detects a changed reader at finish. This affects trace fidelity.

## Bounded checks

From the repository I used ../mi-env/Scripts/python.exe -B -m unittest discover -s tests -p separately for test_admission.py (4 passed) and test_quantity_access.py (6 passed). All 36 scenario effects passed. The local independent and committed expectation files both hash to 680cce48a5e4e36ea5fb5b4597ca8adea1295041c6af7f91909acd5615d6cac7. The test checks selected reasons and outcomes. It does not check every explanation or optional metadata retention. Self, stale and uncertain simulate host withholding. They cannot establish actual verification or withdrawal handling.

Additional temporary synthetic probes with the same interpreter changed use, raw bytes and reader digest individually. Each finish reported different-scope. I varied foundation fixture evidence before writing the product and regenerated matching synthetic approvals and decisions. Provisional yielded unqualified, withdrawn, insufficient and refuted yielded unresolved, and conflicting yielded conflicting. All five withheld as expected.

This is a functional review only. No campaign, holdout, external authority check, full suite, protected candidate verification, governed evidence review, qualification or publication approval. Host authentication, freshness, review applicability and actual computation remain outside these observations. Recheck fixes against their exact successor.
