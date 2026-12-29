# Measurement Index candidate 2 adverse predictions

These predictions apply one change at a time under INTERPRETATION_1.md. The initial read of second-cases.json displayed baseline expected outputs and other baseline cases alongside positive inputs. This limits independence from the baseline. I saw no adverse run, Engine or builder. The predictions concern semantics, with no assumption of a reviewed receipt or a particular diagnostic spelling.

## Shared changes

| Positive call | Extra unexpected=true | Evidence changed to insufficient | Required kind replaced by unfamiliar |
| --- | --- | --- | --- |
| lookup | Reject input | Block on authority-get | Reject document |
| find | Reject input | Block on authority-search | Reject document |
| compare | Reject input | Block on authority-compare | Reject document |
| direct | Reject input | Block on authority-traverse | Reject document |
| closure | Reject input | Block on authority-dependencies | Reject document |
| check | Reject input | Block on authority-rule | Reject document |
| select | Reject input | Block on authority-filter | Reject document |

The exact input set excludes unexpected in every row. For insufficient operation evidence I predict an unresolved operation with no usable decision, even where the underlying local observations are known. The other evidence key, mi-local-structure, cannot establish the missing authority. The profile leaves the representation of a blocked operation less explicit than its prohibition on affirmative use. Changing both the operation kind and requires preserves set equality, but unsupported capability negotiation must fail before evaluation of any call.

## Individual changes

| Call | Predicted result and reason |
| --- | --- |
| lookup | With id set to duplicate and two distinct rows bearing that alias, reject ambiguity. No exact id takes precedence and neither row is uniquely identified. |
| find | The literal query `*` yields an empty list. No projected id, alias or label contains that character. |
| compare | Deleting the right revision field invalidates the document because every field is required. If missing means retaining the field with explicit null, return left revision 2, unknown right and unknown equality, preserving the gap. Body digests differ, kind and namespace agree. |
| direct | Retain the one needs link, its external edition binding and evidence, mark the target unresolved and leave its label unknown. A matching local id cannot supply the missing external observation. This assumes a well-formed external reference including the digest. |
| closure | Reject a cycle. The start record already needs the specification, so the reverse needs edge closes a path to the active root. Omitting the root from successful output cannot mask this cycle. |
| check | With explicit null revision, the comparison of minimum 0 against the target is unknown. Preserve the revision gap and return no boolean decision. |
| select | With minimum 0, put only `01900822b87b44cabee09c3e445db1da` in unresolved. All 115 remaining records have revision 2 and match in id order. Exclude none. |

An empty literal search is a complete observation. A missing external edition and null facts leave material gaps even when part of the answer remains available. These cases test projection behavior only and establish no certification or domain-level measurement claim.
