# Prospective scalar grant checks

Synthetic development design for measurement-index e77e945. The IDs refer to
research/scalar-oracle.psv. I checked both columns by hand against
docs/expressions.md and docs/exact.md, with research/scalar-review.md for
scope and docs/operation-admission.md for the host contract. I did not
run a reader or inspect its implementation. No scientific approval or
qualification follows from these predictions.

## Request assumptions

Each pair uses the same named operator. Bind the complete program and input
document together as one immutable request, including literal exponents,
type declarations and unvisited branches. Keep case IDs, explanations and
predictions outside the request. Use one encoding consistently. The two
requests must differ in actual arguments. Check their digests independently.

Known means a known result with all visited arguments known. The only two
known if results have a typed absence in the skipped branch. Both branches
within each call agree in type. The two programs differ in result type, so
assume a fixed reader and use supporting both. No pair of fully populated
if rows exists in this sheet. A design requiring that would need new rows.

## Independent checks

The final column gives the two calculations in order. All 30 selected
predictions agree with the scalar contract. Expect no visited gaps. Include
the root followed by argument 0 for unary calls and 0 then 1 for binary
calls. For if visit 0 then 1 for the original and 0 then 2 for the replacement.
Each call costs one step except power. Exponents 5 and -6 both require two
squares and two accumulator products. Inversion adds one more step for -6,
giving totals of five and six. Replacement values are counterfactual checks
only. A false predicate is a known result and has no authority effect.

## Historical scope_probe expectations for every pair

Use a fresh synthetic decision covering only the original request. Assume
authenticated historical packages and receipts, resolved prerequisites,
supported features, a trusted decision and a common valid replay instant
of 2026-01-01T10:30:00Z. Hold the operation, target, use, reader, decision
bytes and digest, replay instant and all other host inputs fixed.

1. Start the original in historical mode. Admit it, calculate exactly once
   and require refreshed historical admission with identical scope, decision
   digest and instant before releasing that result for replay only.
2. Present the replacement at entry under the old grant. Only the request
   digest in scope changes. Withhold admission before any calculation.
3. Pair the original admitted start with a refreshed check on the replacement.
   Withhold release and discard the provisional result for this path. Do
   not calculate the replacement or infer current authority from the replay.

Require the inspection to identify the expected synthetic product throughout.
Agreement among empty inspections would give no such evidence. Retain both
scope digests or full scopes and distinguish refusal from a malformed request
or missing capability. No discrepancy was found in the selected scalar rows.
