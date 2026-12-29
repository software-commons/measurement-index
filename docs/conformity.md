# Upper decision rules and calibration ancestry (development)

Use [the request schema](../schemas/domain/conformity.schema.json), measurement.conformity.assess and the [synthetic example](../research/conformity_example.py). The host supplies canonical Commons Engine bytes, their expected digest and externally reviewed decisions. This profile implements one explicitly authorized upper rule. It neither certifies an instrument nor establishes that a result is suitable for a different use.

## Evidence graph

The request names a result, target, common unit, conditions, time, decision rule, uncertainty model, consequence limits and expected input inventory. Resolve exact pins locally and check authority, validity, withdrawals and applicability as of the requested time. Bind each premise to the entire request digest with binding. The definition cannot authorize itself.

List references and calibrations in dependency order. Each subject identifies a distinct result or reference instance. Each calibration names earlier input positions in increasing order and pins its certificate, both relations (standard values to indications, then indication to result), validity, uncertainty contribution, correction and drift evidence. Explicitly justify a zero correction. The last node must be the named result, with a path from every node. A shared ancestor appears once. Preserve correlations in the budget. Do not sum per-path uncertainties. At most 64 nodes and 32 levels including the terminal reference.

For every node-i, using zero-based decimal i, review the anchor's authority or the calibration's input completeness, both relations and certificate, validity interval at use, corrections, drift and residual uncertainty. A broken link cannot receive support. Unknown link evidence can use a pinned gap record and must leave that premise unresolved. Missing required structure is malformed.

| Additional premise | Required determination |
| --- | --- |
| observations | Actual result and support set match the observation, time and conditions |
| compatibility | Same target and basis throughout the decision, with approved conversions and difference units for uncertainties and widths |
| rule-authority | Independently authorized source, version and consequences of false acceptance and rejection |
| rule-scope | The supplied limit, width, inclusion convention and uncertainty ceiling implement the named rule in this context |
| uncertainty-budget | Adequate model, uncertainty kind and coverage, contributions and dependence, correction and drift treatment |
| input-coverage | Reconcile all paths against a separately reviewed input inventory, including omissions invisible to connectivity checks |
| fitness | Other use-specific requirements, independent of the numerical ceiling checked below |

An established exclusion gives invalid comparison. Otherwise an unsupported interpretation takes precedence over unresolved or conflicting evidence. Missing approval blocks the decision. Review every premise even when a different one is decisive. Changing one pin or value changes the request and all bindings.

## Calculation

For tolerance upper bound T and nonnegative width w compute A = T − w by exact rational subtraction. A is a rule parameter visible even when evidence is incomplete. Zero width places the boundary at T. Compare a nonnegative result uncertainty with an inclusive nonnegative ceiling on the same basis. Excess uncertainty yields insufficient evidence regardless of the estimate. Width and ceiling are separately supplied. Neither is inferred from the other.

Compare the entire set of possible reported estimates to x ≤ A for inclusive rules or x < A otherwise. An exact estimate, bounded interval or one-sided set can satisfy the rule everywhere or nowhere. Both are valid comparisons, with rule_met true or false respectively. An overlap containing both outcomes gives insufficient evidence. The support set describes possible reported estimates. It does not automatically represent uncertainty in the true quantity. Do not subtract uncertainty a second time.

The example uses an upper tolerance of 100, a width of 2 and an estimate of 98. Equality passes only with inclusive acceptance. An estimate of 99 fails even though below tolerance. With a ceiling of 1, uncertainty of 2 prevents either conclusion. A shared reference cannot substitute for missing review of either child.

No risk probability, causal attribution, preference or regulatory conclusion follows. Two-sided, probabilistic and adaptive rules require separate profiles. Scientific motivations and qualifications are tracked in the [discovery record](../research/discovery/metrology.md) and claim ledger. These tests verify conditional behavior only.
