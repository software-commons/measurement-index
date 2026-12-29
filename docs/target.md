# Strict target identity

The [descriptor](../schemas/domain/target.schema.json) is an offline
projection of what a definition aims to measure. The [reader](../measurement/target.py)
takes two byte strings, independently pinned canonical digests and a
host-supplied set of understood bindings. It never invokes a method.

| Role | Referent |
| --- | --- |
| object | Bearer or unit of analysis, including relevant state |
| property | Attribute of interest with operational definition |
| valueDomain | Quantity kind and reference convention or classification vocabulary |
| conditions | Required circumstances and applicability |
| population | Target population and opportunity frame |
| boundary | Identified event, interval, point or item boundary |
| inclusion | Positive selection predicate |
| exclusion | Exclusion predicate including exceptional cases |
| estimand | Intended summary or contrast, or individual value or label for an individual target |

Form selects quantity or classification. A domain can define its own
kinds, categories and role records. Every resolved role has a fully
qualified identifier, positive revision and exact content digest under
the host's reference contract. The same identifier at one revision
cannot denote two digests. Resolve aliases before this step.
The host must validate identifier authority, referenced bytes, role
semantics and applicability. A capability is the tuple of form, role and
SHA-256 of the canonical encoded reference including its identity and
revision. A digest in another role cannot satisfy this requirement.
Unresolved roles use explicit states with reasons. Represent an empty
exclusion set by an understood predicate excluding nothing. Inapplicable
or unknown fields do not establish equality.

The strict rule uses the [context matcher](context.md) and distinguishes
a changed form from changed fields within one form. A known unequal role
within that form excludes strict identity even if another role is missing.
Unrecognized required meanings block interpretation. Other gaps block
a positive answer. A different revision fails strict identity even if
independent evidence could support equivalence. Compare those cases under
a separately qualified rule. Unknown profiles or forms are unsupported.
Malformed input and contradictory pins are errors.

A positive result establishes only conditional target identity. Units and
displays can change without changing that target. A procedure, estimator,
instrument, sample, observation history, calibration or protocol can still
invalidate reuse. A material procedure-defined boundary belongs in the target.
No actual observation, private data or population record is copied here.
