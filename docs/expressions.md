# Scalar expressions, development profile 1

The [grammar](../schemas/domain/expression.schema.json) and [rational data type](../schemas/domain/rational.schema.json) describe the recognized syntax. Use local schema resolution. No remote lookup, text evaluation, code references, implicit conversions or calls to application functions. The profile covers exact mathematical scalars and Booleans only. Domain quantities require additional scientific typing. Never erase a unit, target, method or scale to use this layer.

## Contract

Supply separate UTF-8 JSON documents for the program and its inputs. Parse with the pinned common reader. Require unique keys and exact case-sensitive identifiers. Canonicalize both documents with the common encoder and retain both SHA-256 digests. A local dependency names a definition in that same immutable program. An external binding needs a separately resolved and verified import. An unbound name cannot authorize an import.

```json
{
  "profile": "measurement/expression-scalar/1",
  "parameters": {"eligible": "boolean", "n": "rational"},
  "definitions": {
    "half": {"op": "divide", "args": [
      {"parameter": "n"},
      {"type": "rational", "literal": {"numerator": "2", "denominator": "1"}}
    ]}
  },
  "result": {"op": "if", "args": [
    {"parameter": "eligible"},
    {"dependency": "half"},
    {"parameter": "n"}
  ]}
}
```

For inputs `{"eligible":true,"n":{"numerator":"3","denominator":"1"}}` the exact result is 3/2. False selects 3. An eligible input of `{"status":"unknown","reason":"awaiting review"}` produces no value. All declared keys must be supplied even when a branch does not read them. This is a conditional arithmetic example only.

## Static rules

Compile the result depth first from left to right before binding inputs. Each reference and each expansion counts as a node. Root depth is one. A dependency's target begins one level below the reference. Include unselected branches. Bound depth at 32 and nodes at 4096 inclusive. Each declaration table independently admits up to 4096 names. Reject a reference to a definition already on its expansion path, an unbound name or an unreachable definition. Repeated references outside the current path are legal. Require a caller to check the full import graph independently.

- A literal must have exactly the declared scalar type. A parameter inherits its declaration and a dependency its referenced expression type.
- Arithmetic follows the [exact core](exact.md). All inputs and results are rational. Power requires a literal integer exponent.
- Equality accepts two like types. The other relations accept two rationals. All return Boolean values.
- Logical operands and results are Boolean. A conditional takes a Boolean guard and two branches of identical type. Its result takes the branch type.
- Unknown profile, type or operator requires unsupported interpretation. This reader cannot validate an unfamiliar operation's specialized grammar. Malformed known structures are data errors. A declared resource bound exceeded during evaluation requires unsupported computation. Preserve the limiting reason.

Each name and reason is limited to 1024 UTF-8 bytes for bounded expansion of traces. Longer identifiers and reasons exceed this reader's capabilities. The schema covers structural shape. Static checking, availability, numeric bounds and unit or method checks are separate.

Read the profile discriminator before checking version-specific fields. Literal, parameter and dependency nodes reserve their respective tags and reject additional fields. For an operator node, recognize its name before validating its argument grammar. Check a visited power's exponent bound even when its base is missing. An unselected conditional branch undergoes static checking only.

## Evaluation

Visit operands in order. Both operands of binary logic are evaluated. A false conjunct settles conjunction and a true disjunct settles disjunction. Otherwise any absent operand makes the result absent. Negation propagates absence. For conditionals, charge the dispatch, evaluate the guard and visit only its chosen branch. An absent guard yields absence without visiting either branch. Arithmetic, comparison and logic each charge a dispatch after evaluating operands, including propagation of absent values. Apply the additional inner charges specified for power. All uses of a dependency share the request budget and each use pays the full cost. No scalar charge for visiting a literal, reference or parameter.

In place of an input value accept exactly status and a nonblank reason. Available status tags are unknown, unobserved, inapplicable, undefined, excluded, failed, ambiguous, conflicting, censored and unavailable. Keep every visited gap including ones that do not affect the result. Where several absences propagate, use the first operand in expression order as the primary diagnostic. A division by zero or zero to a nonpositive power produces an undefined gap at the expression path. An undefined result is never numerical zero. A bound or malformed operand is a hard failure and cannot be masked by another logical operand.

Return the two digests, static node count, result type, charged steps, ordered visited JSON pointers, gap records and status. Only known results include a value. A missing result gives its reason and originating pointer. A known mathematical predicate conveys no release authorization, empirical truth or scientific conclusion. The adapter must independently enforce operation prerequisites.
