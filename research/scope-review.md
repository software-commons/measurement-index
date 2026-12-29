# Independent exposure assessment

I checked research sources at Measurement Index `31536259cc55c4136d9153ff8d0078d62b0db046` against the retained cold observation at `3efb23b`. Run `python -I -B -S scope-review.py` from work with the historical paired evidence and the source tree in place. The [standalone checker](scope-review.py) reads source tables and retained data directly. I did not import the implementation, build a package, execute sealed challenges or consult outside systems.

I independently reconstructed the 584 sets of prerequisites from the charter, gap reconciliation, search plan, operation families and references. All match the historical ledger. I added six regular branch prerequisites per reference operation. Each exposure includes its starting rows, then all rows whose prerequisites intersect the growing set until no new rows enter. Conflict and opening changes seed only their operation because the ledger defines no corresponding branch. A regular operation use change seeds both the operation and the named branch.

The digests cover sorted unique ID lists serialized as compact UTF-8 JSON followed by LF.

| Exposed rows | Count | SHA-256 |
| --- | ---: | --- |
| Subject 21 and dependents | 115 | `49d22a2864518149ddea78049851f16e61af9e991b9fc6923610f711dca8d178` |
| Subjects 08 and I and dependents | 174 | `40732fc07d9e1e41c60eab111320e2f1b5794000db00567e5cb7a92d9794f104` |
| Direct use changes | 43 | `a202e924121b609b49eb5b0e2e2f7b81e51531b739b57ad85c36ac3907a9f199` |
| Use changes and dependents | 218 | `6ea03c9ce77b2d1399ccece1a0f126c8ced08e021394b240a72d9b8f6c8094de` |
| Subject 21 or use changes including dependents | 326 | `bee159fb43d3c3653c4a73f882b9cab5f46a1dc3f05fbc6663b75abace440e6a` |
| Prior reviewed rows exposed by use changes | 22 | `723413a7cf1dfb5f6d1e03291950483d136dca8f0b3e49fcfd7ebf9bfcc77511` |
| Diagnostic branch targets and dependents | 33 | `95d5e4d2000f289e71f3ebaf9fbccb4c3b68a40bb0fe88ea387ebb2535aba65b` |

The 35 withheld and 2,359 retained occurrences partition every original use by claim path and original index. I checked the 20 narrowed reference uses by comparing the two reviews. The 43 roots comprise 2 subjects, 15 operations, 19 regular branches and all seven references. Their exposure overlaps the holdout only at op/dependency and its six branches. Subject 21 requires its own independent proof. Its declared dependents include 16 operations, 96 branches and 2 searches. No reference depends on it through the declared edges.

## Decision boundaries

- Preserve the 84 historical scoped decisions. The 22 affected rows comprise 08, I, D, M, S, gaps 7–10 and 13 searches. The amended bases recompute as `5010f7833007cfd221e079845c549839a36483ada7c76f2b49acc8b30190af46` for 08 and `443645eeccbc0381e9863772be382eb4899f27541d5f53663777354467f4fcd9` for I. The actual snapshots of I, D, M and S bind the former 08. Even the amended I basis does not directly record a renewed assessment against the successor 08. Reassess those parent relationships in context and bind effective premise digests to subsequent decisions. Retain the original use records separately. A shared group digest for gap or search assignments can change even where the individual premise graph remains stable.
- All 573 controls are assigned exactly once, including conflict controls. Fourteen operations use separate conflict supplements. The opening withdrawal on op/rule lacks a branch or control. Do not infer that all accepted controls have affirmative scientific support. Forty-one have empty retained roles, including six supported cases. Preserve synthetic restrictions and distinguish a successful structural exercise from scientific support. Verify coupled rejection on traversal against the controlling dependency request.
- Thirty scalar discrepancies retain agreement by class only. The 15 arity cases address malformed branches and the 15 literal type cases address unsupported branches. The affected reference obligations are duration, exposure rate and proportion. Record the adopted location convention and a separate decision on conformance to it. Preserve original predicted and observed fields. For duration case d6 retain the original prediction of insufficient evidence and observed invalid alignment. Explicit false alignment violates the method. Missing alignment would withhold the comparison for insufficient evidence. Check both against the successor before carry-forward.
- The 228 rows outside the three exposure screens remain subject to evidence currency, actual source and implementation scope, changed dependency checks and independent decision criteria. The counts cannot certify release readiness. No scientific authorization, source eligibility decision or publication follows from this historical review.
