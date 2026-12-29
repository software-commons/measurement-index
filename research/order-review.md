# Independent development review of order controls

2026-12-29 10:22:34 UTC checkout check, software-commons/measurement-index 20b6a3655cf8e82f722a1bd63063912858f5a221 relative to 04d60943e56e01e9c41e671aeba47115ad3fbced. Local synthetic implementation review only. I read AGENTS, adoption, CI, governance, pinned SCES standard and protocol, SCIRS 2.0, its action supplement, interpretation and action review protocol, the observation and Pareto rules and the oracle before inspecting the implementation. Also checked admission rules. Both independent files in the parent agree after newline normalization. The repository PSV SHA-256 is 6e923ec1abe921af5af024dc4c8800e25af8a0ecdf34e0a492a2e9e4752a4028.

## Findings requiring attention

1. The reader fingerprints in research/order_controls.py omit rational.schema.json for all three operations. The G and P manifests also omit observation-limits.schema.json. See pareto.schema.json lines 116 and 157 and observation-limits.schema.json lines 38 and 59. These definitions can change without changing the corresponding reader fingerprint. The combined operation_briefs.sources includes observation-limits via R but also lacks rational. Include both in COMMON and test pin coverage.
2. The existing generic research/scope_probe.py verified function checks consistency of inspection across traces but accepts replacing inspection with an empty object in start, end, after and crossed simultaneously in all three case 7 results. A shared loss of inspection evidence can pass this grader. Compare to an independently determined inspection or check its required content. This is a grading limitation. Actual replays retained the inspection and correctly refused substitution.

## Reproduction

Used ../mi-env/Scripts/python.exe -B with tests.test_intervals (3 passed) and targeted in-memory probes of research.order_controls.report and the readers. 24 of 24 matched with zero outcome disagreements. Reviewed the six ordinary branch assignments per operation, with two supported examples each, plus three separate conflict controls. This adds 18 populated branch slots. I inspected the aggregate wiring statically and did not execute the aggregate campaign.

* R1 and R2 are subsets, R3 excludes the only point, R4 supplies no support and R8 permits 2 and 3 with opposite membership. Results were true, true, false, withheld and withheld respectively.
* With t at most 2, a and b pass and x gives a the advantage. G1 and G3 exclude c at 3, retaining the x gap in G3. G2 admits c throughout (1,2] and its x of 0 beats both. G4 lacks t and G8 straddles 2, so both keep a only conditionally. Only G4 has a missing t.
* P1 favors a twice. P2 reverses x only and retains both. P3 allows x equality with y tied, leaving no frontier. P4 and P8 keep the distinct missing and conflicting y states with no pair.
* Each fifth and sixth case produced its expected DataError or UnsupportedOperation and relevant detail. For each seventh case I checked independently serialized request hashes, scope equality except inputs, original calculation equality to case 1, same start and finish, and rejection at both changed checks for different-scope. A spy saw exactly one assessment of original bytes per replay. Deleting individual top-level output fields from each ordinary comparison was detected.
* Separate conflicting endpoint-support and guards reviews on R1 and G1 withheld affirmative outputs without invoking relation, checked with a raising stub. These two checks are outside the 24.
* For 27 distinct witness sets, independent extrema comparisons yielded 1,458 of 1,458 matching preference results. Totals were 252 each strict direction, 74 each weak direction, 6 equal and 800 unresolved. This covers the finite fixture shapes only.

No holdout, network, full suite, qualification, release decision, real authority verification or repository edits. Recheck changed fingerprints and grading on any successor.

## Remediation retest at 2026-12-29 10:24:20 UTC

Reviewed 92d50b186813dde4cbe46d467717a7ec4001399e against 20b6a3655cf8e82f722a1bd63063912858f5a221. Both earlier findings are resolved for the exercised development scope. Used ../mi-env/Scripts/python.exe -B, loading the earlier control modules and scope probe from Git in memory. Reader implementations and fixture inputs were unchanged by this diff.

* Membership 32/32, history 24/24 and order 24/24 matched on each revision. All 70 ordinary rows were canonically identical. The ten substitution cases preserved identical requests, answers, matched flags and reader calculations. The four membership traces remained byte-identical after removing the added inspection digest. Six history and order reader fingerprints changed as intended, with new synthetic grants.
* Independently recomputed all ten installed reader fingerprints from actual manifest paths and file bytes. Checked local external schema references within each manifest and the combined set of directly listed and reader schemas (16 distinct schemas). All resolved. Both missing schema bindings identified above are present where required.
* All 40 inspection traces matched their corresponding host digest. Simultaneously replacing all four inspections with empty objects now fails grading for 10/10 substitutions. Repeating with the digest also reset to the digest of an empty object failed 10/10. These checks rely on a trusted synthetic host and do not authenticate an issuer.

No campaign, holdout, network, full suite or release qualification. Aggregate source wiring was reviewed statically. No repository changes.
