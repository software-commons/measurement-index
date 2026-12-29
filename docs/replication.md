# What is being repeated?

Development operation `measurement.replication.assess(raw, expected_digest, decisions=...)` checks an ordered pair of executions against a declared design. See the [schema](../schemas/domain/replication.schema.json), [synthetic examples](../research/replication_example.py), [source review](../research/discovery/sampling.md) and [metrology review](../research/discovery/metrology.md).

A valid comparison authorizes no inference of agreement. A rerun can disagree with its original. A new independent study can yield an inconclusive estimate. Report the exact mode and retain the separate consistency criterion, uncertainty record, study question, identity mapping and design. The output always marks agreement as not assessed.

## Four distinct designs

| Mode | Required conditions in this bounded profile |
| --- | --- |
| computational-replay | Distinct execution. Same ordered source event pins, input manifest, steps, method, code and conditions of analysis. Require review that the computation actually ran again. |
| independent-replication | Distinct executions, studies and input manifests with disjoint source events. Require affirmative new-data and independence warrants covering collection, shared units, cluster structure, treatment history and analysis. This is stricter than simply asking whether a study collected its own data. |
| repeatability | Distinct executions and disjoint reading events. Same procedure, operators, system, operating conditions and location. Review the time period and same or sufficiently similar objects. |
| measurement-reproducibility | Distinct executions and disjoint reading events. Different locations, operators and measuring systems. Review object comparability. Retain procedural and environmental differences for protocol review. A change of apparatus alone does not meet this profile. |

Use exact canonical Commons Engine bytes and the digest of their canonical encoding. A side's events are the full ordered provenance list of original readings, even for retrospective computations. Each list contains 1–4096 unique identities with distinct digests. The two lists may contain events from the same subjects. Event disjointness does not establish independence. Use the [matched design](matched.md) when a dependence model is needed.

Each execution, event or factor pin identifies the corresponding immutable record, including identity in its hashed content. For a fixed factor supply the same canonical record on each side. Changing only a revision or copying identical bytes under a different ID cannot establish a distinct study, execution or apparatus. A changed record is insufficient by itself to establish a material change. Review the identity basis, aliases, scope and underlying records, including whether operator or instrument sets overlap. Use null for an unavailable factor, never for an execution or event. A null outside the required factors still needs a justified treatment in protocol review.

## Host decisions

Obtain current external decisions keyed by binding(request digest, premise). For identity verify all event and factor mappings, including complete input manifests and equivalence of the represented material. For question confirm that both sides address the pinned question. For provenance verify complete event rosters, actual executions, exclusions and transformations. For protocol and compatibility verify selection, assignment, controls, applicability, populations, estimator, method compatibility and any allowed differences. For criterion-scope and uncertainty require an applicable standard of comparison with appropriate uncertainty treatment. Check the mode-specific warrants in the table as well. Do not supply a decision from the request itself.

The report retains the exact request digest, reviews, factor relations, shared event IDs and hashes, missing factors and mismatches. An established exclusion or a mismatch supported by identity review gives invalid comparison. Unsupported interpretation follows, then insufficient evidence for unresolved premises or missing required factors. Disagreements remain diagnostics until their identity mapping is supported. A successful check establishes design compatibility only. The profile cannot compute a reliability coefficient, estimate a population effect, determine how close results must be or verify release reproducibility.

## Sampling illustration

The [two-stage example](../research/sampling_example.py) reuses the scalar evaluator. In a single selection path assume first-stage probability 1/5 and conditional second-stage probability 1/10. The product is 1/50 and the base weight is 50. Separate illustrative nonresponse and coverage factors of 6/5 and 5/4 give 75. Unit factors preserve 50. The example requires positive factors and probabilities at most one. Unknown adjustment data propagate as a gap. It does not model overlapping selection paths, justify adjustments, or estimate variance.

Record the source materials at each stage, target population, eligibility and exclusion reasons separately. Unresolved eligibility after unsuccessful contact is a gap. Reusing the example in a weighted summary requires an independently supported design, target, roster, inclusion probabilities and adjustment method. The total weight must never be interpreted as a count of independent replications.
