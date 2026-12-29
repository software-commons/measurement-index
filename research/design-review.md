# Independent check of the seven successor design rules

On 2026-12-29 UTC the design_decision subtask inspected the local
Measurement Index at a276fa870fe4edcf46dddad0224a0d006db14476 and the
third inspection ZIP, SHA-256
`815480e1575182a2faea5ac686ca72d2594d56774e7a47d860dddf80f2cf898b`.
Its knowledge document SHA-256 is
`f87fb3223169a304f3e6d11478cd301574c95e742b8d3ca39a18b3761810e05b`.
This was an internal consistency review of the strict design question.
I saw project context and the earlier adapter and tests. I used no
candidate matcher results to calculate the expectations below.

I reopened the evidence standard and Codex protocol at
ab26f278422772f2d9e5d4dd016407d14372a710, checked the repository adoption
and CI pins and confirmed the policy-only bundle digest. I also read
SCIRS 2.0, common interpretation, action evidence and action review at
efaa64cf272f219f03ea78433f0db3d05182d8a3. The design inputs were the
seven embedded definitions and rules, research/references.psv,
research/reference-conditions.md, research/reference_conditions.py,
research/reference-science.md, research/reference-science.psv and
docs/context.md.

## Reconstruction

Using isolated Python standard-library reads, I checked the ZIP digest,
all 117 attachment hashes, and the seven canonical definition strings
including their terminal LF. Operation lists agreed with references.psv.
All 37 claim file digests matched their definition bindings. Their
reference, ID and revision triples exhausted the previous use table.
Twenty narrower uses copied the restrictions exactly. The other 17
carried accept decisions in that table. This verifies the join, without
new external source inspection or renewal of those assessments.

I reconstructed a context-match/1 rule for each axis list from the
strict design specification. The exact profile is
`measurement/context-match/1`, operation `match-design`, use
`strict-design/<id>/<canonical definition SHA-256>`. Each axis meaning
appends a slash and the axis key, with relation `same-label` and empty
prerequisites. Sorted compact UTF-8 JSON and one final LF gave all
seven embedded rule digests. Substitution of each recorded prior
canonical definition digest reproduced its different prior design
digest. Every definition revision increased by one. An old meaning
cannot be treated as a current capability by dropping the digest.

## Decisions within the conditional question

I accept the named axes for agreement of the listed design conditions
only. The examples below challenge broader readings. They are thought
experiments about these definitions, with no validation of an actual
instrument or observation.

| Definition and revision | Axes | Required interpretation and counterexample |
| --- | ---: | --- |
| Duration 3 | 6 | Event pair includes pairing semantics. Two clocks can share a unit and nominal tick while one excludes suspension. This is a clock-basis difference even if no suspension occurred. Verify any bridge before admission. False alignment violates the method and unresolved alignment cannot supply a bridge. Agreement cannot establish physical zero or resolve ordering uncertainty. |
| Eligible count 3 | 5 | Grain and identity reconciliation matter separately. For two rows about one event, row count two and distinct count one can each be intentional. Agreement on a completeness requirement supplies no proof of actual enumeration. Verify both frames and any disjointness separately. |
| Proportion 3 | 5 | Resolve grain and identity rules as part of membership and frame. A successful request among two requests and a successful attempt among two attempts can both give one half while measuring different units. Verify containment on each side. Equal counts can hide a foreign qualifying ID. An empty denominator cannot yield a share. |
| Exposure rate 3 | 5 | Risk and period must distinguish subject-time from wall time. Two subjects simultaneously exposed for one hour supply two subject-hours, even though the clock advances one hour. Check actual support by subject, aligned units and enrollment separately. An event exactly at the exclusive end fails that interval. |
| Sample mean 4 | 4 | Estimand includes target quantity and population. Membership includes observation grain. Compare equally justified weights and verify common aligned coordinates. Equal weighting of two groups with values (0) and (6,6) gives a mean of means of 3 versus an individual mean of 4. These are different weighting or membership decisions. |
| Empirical quantile 3 | 7 | Probability and estimator identify distinct requirements. On (0,10) at half, the declared inverse rule selects 0 and midpoint averaging gives 5. Even full axis agreement for the same transaction sample can describe cost on one side and duration on the other. Verify common quantity, admissible scale, increasing conversion and order across the pair independently before substitution. |
| Ordered judgment 2 | 5 | Instrument includes anchors, language, code order and intended use. Panel covers the protocol and training. Identical code strings with changed anchors cannot establish agreement. Require validated use separately. Known disagreement survives an absent panel slot. An incomplete panel without disagreement cannot yield unanimity. No linked-form inference is available here. |

A host must bind the pair, original evidence, identity and applicable
revisions, permissions and independently established meanings. Establish
both sides' admissibility and any pair-level prerequisites separately.
If either is in doubt, withhold actual substitution. In particular,
matching axis labels cannot check common units or recover absent
scientific support. Do not derive the host's vocabulary from the rule
being tested. A different supported comparison question requires its own
qualified conditions.

## Independent expectations

Reject omitted axes, altered rule pins or out-of-scope use before
comparing. Never accept an arbitrary string such as "failed" as
agreement from the pair resolver. For a structurally valid question
represent each axis by one of five abstract cases. A denotes proven
agreement, D a proven difference, G an explicit unknown, C conflicting
evidence and U an unsupported meaning. Missing information and conflict
retain distinct status and reason. Neither is evidence of a difference.
When projecting a pair gap to both sides keep the original asymmetric
evidence outside the projection. Two identical gaps do not match.

1. Any U gives unsupported interpretation even alongside a D.
2. Otherwise any D defeats this strict use because every axis is
   independently required. Retain all other gaps and conflicts.
3. Otherwise any G or C gives insufficient evidence.
4. Only all A gives a valid comparison of the specified conditions.

I enumerated the Cartesian products of these five symbols in Python
and checked counts by subtraction. For n axes the four counts in the
order above are `5^n - 4^n`, `4^n - 3^n`, `3^n - 1` and one.
With one four-axis, four five-axis, one six-axis and one seven-axis
rule the 106,875 abstract vectors give 82,043 unsupported, 20,863
invalid, 3,962 insufficient and seven conditionally valid. These are
independent expected counts over the stated abstraction only. They
measure neither executed reader coverage nor the frequency of outcomes
in any real population.

No new scientific claim, approval, authenticated publication review,
external observation, campaign result or sealed challenge follows.
Repeat on changed meanings, host admission rules, evidence, definitions,
profile or interpretation. No rule licenses pooling, inference,
performance ranking or a claim of scientific equivalence.
