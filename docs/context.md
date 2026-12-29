# Conditional context matching

The [matcher](../measurement/context.py) checks a narrow question. Given labels already resolved to a shared meaning, does a pair of descriptors meet a specified set of equality conditions? A downstream owner defines the conditions. The host supplies a previously pinned rule digest and the exact meanings it understands. Accepting the schema grants no semantic knowledge.

## Input contract

Use the common reader and canonical encoder. Supply [the rule](../schemas/domain/context-rule.schema.json), its expected canonical SHA-256 from outside the request, and a separate request. A rule names an operation, intended use and a nonempty table of required conditions. Each condition declares a meaning identifier, a relation and the list of other conditions that must match before this difference alone excludes the comparison. The list concerns observed matches only. It never calls another rule or depends on its decision. A missing prerequisite, duplicate or self-reference is invalid.

The request must have exactly operation, use, left and right. Operation and use must agree with the rule. Both descriptors must have exactly the required keys, even when both would otherwise omit the same information. A label is a nonblank string resolved under the meaning identifier. Compare exact Unicode sequences. A gap must be an explicit status and reason as in the [scalar profile](expressions.md). Never treat two identical missing states as a match. Bound condition count at 4096, prerequisite references at 65536 and each token at 1024 UTF-8 bytes.

## Decision table

| Preconditions | Conditional outcome |
| --- | --- |
| Malformed data, changed rule digest or outside scope | Reject the definition or request before comparing |
| Unknown profile | Raise unsupported capability |
| Unknown required meaning or relation | Unsupported interpretation, even if another condition differs |
| At least one known difference with all its prerequisites matched | Invalid comparison |
| Other gaps or differences without an established exclusion | Insufficient evidence |
| Every condition matches | Valid comparison for this question only |

Process conditions in code point order, left before right. Retain all discrepancies, gaps and unsupported requirements. The exclusions list identifies locally sufficient differences under the recognized part of the rule. It cannot decide an unsupported operation. Report the rule and request digests. Never infer equivalence of methods, scientific authorization, a superior alternative or a performance threshold from this check.

For example, if the rule says a statistic mismatch independently excludes substitution, a mean cannot answer a percentile request even with unknown load. If exclusion depends on matched load, that same pair remains unresolved. A procedure using a different relation, such as equating two instrument editions, needs separately qualified logic.

## Authority boundary

The outer adapter must resolve the meaning identifiers, bind both owners and methods to evidence and permissions, check applicability and enforce qualification for the exact use. It must preserve all reader statuses. The conditional matcher cannot certify those inputs. Never build the required field list from the provided descriptors or the understood meanings from the submitted rule. The [synthetic demonstration](probe.md) supplies an independent field list and retains its synthetic-only status.
