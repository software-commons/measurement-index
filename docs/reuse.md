# Directional historical comparison

Development operation `measurement.reuse.assess(raw, expected_digest, left_bytes, right_bytes, rule_bytes, understood=...)`
accepts a pinned [assessment](../schemas/domain/reuse.schema.json), two complete
[histories](history.md), a separate [rule](../schemas/domain/reuse-rule.schema.json)
and the host's set of recognized meanings. Use fully qualified IDs. See the
[synthetic cases](../tests/test_reuse.py).

## Scope

Bind each side by canonical history digest, selected state (baseline or end)
and exact observation reference. Select an operation and use. Verify the
rule identity, revision, digest, operation and use. Direction is fixed by
the ordered endpoints of the pinned assessment. A reverse comparison needs
a separately warranted assessment. Matching measurement bytes alone cannot
supply one.

Across both complete histories require one digest per reference kind,
identifier and revision. This includes earlier states, other branches,
interventions and transitions. Evidence, bridge and uncertainty pins
in the assessment share a reference namespace. Use fully qualified
identifiers to avoid ambiguity.

## Evidence review

Call `measurement.reuse.review` with the same inputs plus the host's
`decisions` dictionary for a warranted conditional result. Read its
top-level outcome. The nested inspection is the structural assessment
only. Each binding commits to the ordered request digest, escaped role
path and exact reference. Verify the rule's authority, scope, identities
and complete condition inventory under /rule. Review each comparison
against both histories. For a bridge verify the mapping, direction,
target domain and uncertainty separately from the supporting evidence.
Withhold a positive outcome until even the irrelevance judgments have
support. Assess freshness and withdrawals outside the supplied document.

An excluded or disputed warrant removes support for that assertion.
It cannot establish the opposite assertion. A scientific exclusion needs
an affirmative warrant for a material difference and the rule, plus all
the required direct matches and their bridge evidence. Unrelated evidence
gaps cannot reverse that finding. Unknown rule meanings prevent interpretation
of the inventory. Otherwise an unsupported warrant prevents a decision
when no exclusion is established. Report absent, conflicting or rejected
support as insufficient. Retain the numerical conversion and its
qualification separately. This review cannot execute an unfamiliar bridge.

The rule declares meanings and relevance for subject, method, implementation,
instrument, calibration, protocol, clock, enrollment, input task, workload,
population, environment, judgments, exclusions, bounds, missingness,
allocation and analysis. Require all of them even when inapplicable.
Add other necessary dimensions in both documents. A rule must require at
least one relevant dimension. Unknown meanings block interpretation.

Preserve an explanation for every dimension. Each positive match, material
difference and finding of irrelevance needs an evidence reference. A bridge
also needs the exact mapping and uncertainty references. A missing decision
is explicitly unresolved. Where subject, clock, method or population pins
differ, an equality assertion is invalid. Use a scoped bridge, difference,
warranted irrelevance or unresolved state. Conflicting bytes under one
endpoint record identity and revision invalidate the request.

## Conditional outcomes

A rule lists the necessary matching dimensions for each exclusion. These
are direct requirements on the reported decisions. They are never recursive
inferences. Only an equal or bridged decision on a relevant dimension counts
as a match for this purpose.

1. Unknown meanings yield unsupported interpretation.
2. At least one understood difference with all prerequisites established
   yields invalid comparison. Retain unrelated missing decisions.
3. Unresolved conditions or differences without established prerequisites
   yield insufficient evidence.
4. Otherwise the declared conditions permit comparison. Preserve the bridge
   list so consumers distinguish direct and converted cases.

All outcomes are conditional on the supplied premises. This reader checks
record structure, direction and consistency. It cannot certify factual
claims of equality, authenticate evidence, fit a linking model, apply a
conversion or establish a scientific conclusion. Check external warrants
against both histories, the exact operation, use, intended direction and
uncertainty before relying on a result. Changing an assessment requires a
new digest and independent verification. Never overwrite original evidence.

Invalid documents raise DataError. Unfamiliar profiles, dispositions and
capacity overruns raise UnsupportedOperation. The rule admits up to 4096
dimensions and 65536 direct prerequisites in total. Each input history is
separately bounded.
