# Inspecting measurement definitions offline

A [definition](../schemas/domain/definition.schema.json) states what the owner intends to measure and the conditions under which the result can be interpreted. The record is a parameterized description. It contains no observation and cannot run code. A consumer may inspect the declaration even when the method is unfamiliar.

## Development collection

Run `python -B -m research.reference_inventory ../sces` with the
[pinned reader and validator](governance.md). This checks the seven
candidate files, resolves their exact evidence bytes and requires each
cited claim revision to pass the pinned eligibility and source edition
checks. Without the checkout argument the command only inspects the local
inventory. Neither mode establishes that the listed evidence suffices
for a particular use. The result remains inspection-only.

| Candidate | Required distinction |
| --- | --- |
| [Elapsed duration](../registry/candidates/reference/duration.json) | A recorded zero at finite resolution differs from missing timing. |
| [Eligible event count](../registry/candidates/reference/eligible-count.json) | Event identity determines cardinality regardless of repeated records. |
| [Eligible proportion](../registry/candidates/reference/proportion.json) | Every numerator ID must occur in the denominator and every denominator ID in the frame. |
| [Exposure rate](../registry/candidates/reference/exposure-rate.json) | [Union intervals per subject](exposure.md) before summing exposure across subjects. |
| [Finite sample mean](../registry/candidates/reference/sample-mean.json) | Preserve observation grain and equal weighting. |
| [Empirical quantile](../registry/candidates/reference/empirical-quantile.json) | Specify the inverse empirical rank and local endpoint conventions. |
| [Ordered judgment](../registry/candidates/reference/ordered-judgment.json) | Require complete unanimity and preserve disagreements. |

The [worked examples](../research/reference-cases.md) cover two uses and an adverse case per candidate. The independent reader of the initial drafts identified missing details about endpoints, frame containment, rational inputs, ID ordering and panel identity. The drafts above incorporate those corrections. These examples precede the freeze and cannot satisfy post-freeze qualification.

## Consumer contract

Use `measurement.definition.inspect(raw, expected_digest, owner=..., namespace=..., resolve=...)`. Pin the SHA-256 of the Commons Engine canonical JSON encoding from a trusted inventory. Check owner and namespace against an external mandate. Identity within that scope consists of the local ID and positive integer revision. Preserve distinct revisions and reject conflicting bytes for the same identity when assembling a collection. The declaration ID is local to this profile. An enclosing [product](product.md) has a separate opaque record key. A release must bind both identities and the exact body in its inventory.

Read parameters as named input obligations. Method, applicability, missingness, comparison, direction and limitations are mandatory textual statements. The operations list names required concepts in the owner's vocabulary. It is unordered for evaluation purposes and cannot dispatch calculations. Pin actual operation rules and feature dependencies in the enclosing product. Check formula types, units, applicability, source observations and comparison requirements through the appropriate domain profiles before any computation. For example, the [sample reader](sample.md) supports several estimators. Only inverse-empirical fits this quantile declaration.

Supply a local resolver scoped to the declaration's evidence collection. On (claim ID, revision) return original JSON bytes or None for absent material. Never treat an untrusted identifier as a file path or URL. Each record must identify its kind as claim and match the exact ID, revision and raw digest. No global registry or network lookup is required. The evidence use labels identify candidate lines of inquiry. Some refer to specific applications or competing choices. Matching bytes cannot establish relevance to every clause. Require separate field and branch bindings, authority checks, independent decisions and withdrawal checks for active use.

Invalid known shapes, duplicate claim identities, contradictory pins or authority mismatch raise DataError. Unknown profiles and capacity overruns raise UnsupportedOperation. Catch the latter first. Each collection has a 64-entry limit and each text field has a 1024-byte UTF-8 limit. Schema checks are preliminary. Missing claims are listed under unresolved. Even complete resolution yields inspection-only status, with interpretation unassessed and execution unrequested. A consumer must retain these distinctions.

## Reproduction

Run `python -B -m research.reference_inventory` to enumerate the seven local candidates, check declared operation membership and original claim bytes, and emit their current canonical pins. The command derives a working inventory from the checkout. It cannot authenticate the checkout or authorize an edition. Run `python -B -m research.check_examples` for structural schema checks. The local scope list constrains this collection alone. Independent publishers can use the same reader with their own namespace, terms, resolver and evidence.
