# Independent prospective expectations for separate evidence

Synthetic exercise only. I read measurement-index 6eedcf58b1fe0717f3e9e78769bffa0278b1fac6, research/common_example.py, and commons-policy efaa64cf272f219f03ea78433f0db3d05182d8a3, docs/standards/INTERPRETATION_1.md lines 7–37. These are predictions from the fixture and profile, without inspecting implementation, tests or results. No scientific or release determination follows.

Replace the shared fixture key with one distinct supported key per local operation name, record id, record.field and source→target link (all links are needs). This gives 7 + 4 + 8 + 4 keys. No approval applies, so every case remains unqualified. Start each change from this baseline. Change only the named key. Keep the query fixed.

## Baseline and reversal

| Operation and input | Expected observation |
| --- | --- |
| read get(b) | Exact b, label TIME, aliases [duration], revision 1, shared true, needs a, with original evidence references. |
| find search(TIME) | [b,c]. Both labels fold to time, then id breaks the tie. |
| fields compare(a,c) | In declared order, shared (true,true) equal, revision (2,2) equal. Exact a wins over the alias on c. |
| direct traverse(b) | One local target a, resolved, with link evidence. |
| closure dependencies(d) | [a,b,c]. Visit b before c despite stored link order, finish a first, count the shared prerequisite once, omit d. |
| select filter(minimum=2) | Matched [a,c], excluded [b], unresolved [d]. Both 2s meet the inclusive bound, 1 fails, null stays unknown. |
| check rule(a,minimum=2) | True because 2 ≤ 2 and shared is true. |

Reverse only the record sequence from [d,c,b,a] to [a,b,c,d] and repeat each request. Expect the same semantic answers and ordering, including the same gaps if combined with any case below. Recompute the fixture source over the new sequence. Document and source identities can change. Compare meanings and correct bindings, without requiring identical result bytes.

## One operation key changed

For each row independently run once with its named operation withdrawn and once with it conflicting. Preserve the specific adverse state and operation evidence in either case. Supported data alone cannot support an affirmative decision under the affected operation. The following identifies what loses support in both runs.

| Key | Affected claim |
| --- | --- |
| read | Endorsement of b as the resolved answer. |
| find | Endorsement of [b,c] as the search result. |
| fields | Both equality judgments. |
| direct | Endorsement of a as a resolved prerequisite of b. |
| closure | Endorsement of the prerequisite sequence for d. |
| select | The partition as a decision, including admission of a and c. Preserve the separate null gap on d if evaluated. |
| check | The positive rule decision on a. |

## One data key withdrawn

Each cell is a separate case. “Control” predicts unchanged semantics because the operation does not use that item. A returned original observation must still expose its evidence context.

| Operation | Record | Fact | Link |
| --- | --- | --- | --- |
| read | b loses record support. Exact id still identifies the stored observation. | b.revision remains recorded as 1 with a gap in support. | b→a remains recorded with a gap in support. |
| find | b is still a textual hit with a record gap. c remains supported. | b.revision control | b→a control |
| fields | c loses support as the right operand for both judgments. | c.revision makes revision equality unknown for decision purposes. Shared equality remains true. | c→a control |
| direct | a has a target support gap despite the stored edge. | b.revision control | b→a has an edge support gap despite the existing target. |
| closure | b lacks record support. The c branch independently reaches a. | b.revision control | d→b cannot establish b as required. The d→c→a path still supports [a,c]. |
| select | c loses support for inclusion. Expect matched [a], excluded [b], unresolved [c,d] under record gating. | c.revision yields matched [a], excluded [b], unresolved [c,d]. | c→a control |
| check | a loses support as the subject of the positive decision. | a.shared gives true AND unknown, hence unknown. | b→a control |

## Limits of the profile

The minimum is faithful observations, traceable evidence and material gaps, no affirmative reliance on withdrawn or disputed premises, and no qualified status. Preserve the bound inputs, operation and document identities and versions. A gap alone does not establish falsehood, absence or an empty result.

The cited lines do not prescribe a universal error, sentinel, list suppression policy, or exact propagation of parent record state to separately evidenced fields. The table uses conservative record gating for decisions. Structural lookup, literal hits, stored values and graph reachability can still be reported as observations with explicit gaps. A structurally resolved target need not have supported evidence. Distinguish an unsupported decision from a labeled replay when assessing any retained value. Additional evidence inventory entries alone do not imply reliance on a control.
