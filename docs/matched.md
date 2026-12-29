# Complete exact matching (development)

Use [the schema](../schemas/domain/matched.schema.json) and measurement.matched.assess with canonical Commons Engine bytes, their expected digest and consumer decisions. The request concerns one ordered two-arm comparison. Every row identifies a distinct observation record, including its own identity in the hashed content. No alias or repeated revision of an observation is allowed. Labels are scoped to the request and role. Control keys pin definitions for exact value identifiers. Null means unknown. Omission of an entire pair can only be detected against the independently supported roster.

The protocol defines eligibility, unit mappings including nesting and crossing, allowable differences, period and exposure rules, planned pairs, contrast sign, weight method and multiplicity family. Attach their immutable references through the design. The consumer verifies actual records and the cited decisions outside this check. For each premise use binding(request digest, premise) to look up a current decision. Never take these decisions from the package. Roster covers complete membership. Assignment covers arm and unit mappings. Matching covers natural correspondence, including any period rule. Exposure, environment, order, prior interventions, carryover, washout and confounding each require affirmative review even when a supported rationale establishes nonapplicability. Dependence-model covers the requested use of the contrast with its actual clustering and repeats. Compatibility covers the full design, measures, populations and comparison rules. A decision has to be reassessed on withdrawal or expiry even if the request bytes are unchanged.

Require one treatment and one comparator per pair, same block and replication, and equal known control values. Return malformed data errors for duplicate arms, incomplete field sets or inconsistent pins. Preserve every mismatch. An explicit independently warranted exclusion or a decisive mismatch invalidates the comparison. Otherwise an unsupported required premise prevents interpretation. Any missing mate, unknown control, conflicting or unresolved required decision withholds all contrasts. Preserve all reasons. Only on success emit row keys in treatment then comparator order. Do not subtract values, infer effects or silently drop an unmatched row.

For a decisive difference, roster must establish the compared observations,
assignment must establish arm, block and replication labels, and matching
must establish correspondence, exact-key policy and meaning of the labels.
Environment additionally warrants the actual control values and common
coding for a control difference. These warrants concern applicability
and identity, independent of whether the values agree. An unrelated
carryover gap cannot restore a pair excluded by a verified mismatch.
Inspect mismatch_review for the roles needed by each discrepancy.

Four readings across two repeats on two assignment units in one replication give two pairs. Neither pair count nor distinct unit count establishes independence. Report the replication label count separately as independently justified only when a current independent-replication warrant covers the full partition and the comparison passes. No effective sample size follows. Tolerances, partial matches, alternative cardinalities and incomplete block algorithms require separately qualified profiles. See [design research](../research/discovery/design.md) for scope limits. These policies are development choices and have no release qualification yet.
