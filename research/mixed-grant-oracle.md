# Prospective mixed grant checks

Synthetic development design for measurement-index at
`cf291b37efffb1d409a82a4212548f7af0d69c51`. I checked both columns by
hand against the sample, linear, covariance and specialist profiles in
docs, using their research oracle sheets and reviews for the inputs.
The historical predictions follow docs/operation-admission.md and the
scalar grant design. I did not inspect implementation code or tests,
run readers or examine campaign results. These cases carry no scientific
authority, qualification or publication decision.

## Request assumptions

Resolve sample IDs in research/sample-oracle.psv and scenario names by
operation in the corresponding linear, covariance or specialist oracle.
Bind the complete immutable request in one consistent encoding. Exclude
case labels, explanations and predictions. Check the actual request bytes
and digests independently. Assume correct evidence reference shapes,
valid pins, supported reader revisions and ample budgets throughout.
Keep the same pinned unit system where required. Count needs no units.

Use a fixed synthetic target, reader and use within each pair that can
handle either request independently. Some sample pairs change scale,
frame or method. In particular w08 targets individuals through group sizes
and w09 gives groups equal weight. Preserve that distinction in the
request. In q01 and q03 only the estimator needs to change. A grant
covering either choice alone cannot cover the other.

## Semantic cross-checks

The final column records the two predictions in order. All 16 sample
results are conditional. Count tokens represent membership only. Use
alphabetical IDs and stable tie order. The median contributors are d and c
with upper weight 1/2, then a alone. The quartile contributors are b alone,
then b and d with upper weight 3/4. A single contributor has weight zero
on the repeated upper rank.

All 12 linear and covariance results are complete conditional values.
Use t in seconds and x in metres, with the z row in kilograms and result
columns a and b in kg/kg and kg/s for composition. Zero replaces the
first vector or the entire right map. Keep the subtrahend fixed. For
covariance read uu, uv, vu, vv in ordered product units. Identity keeps
seconds and metres, while both propagated outputs use kilograms. With
cross term 1, multiplying the map [(2,1),(1,-1)] by the covariance
gives the two intermediate rows in the sheet. With cross term 6 the
input is the outer product of (2,3), which maps to (7,-1). The zero
second pivot is admissible.

For each specialist pair bind the unchanged descriptor, the complete
host set of understood feature digests and the full inventory of premise
decisions keyed by descriptor digest and premise. Preserve the single
understood feature, both ports, all four questions, the named assumption
and every common review. Start with all supported and change just the
indicated review to excluded. The descriptor digest alone misses every
such substitution. Keep these reviews separate from the outer admission
decision. All 12 interpretations retain `unsupported-computation` and
`inspection-only`. No specialist implementation loads or emits a value.
Only the logarithm exclusion concerns applicability. The other five
exclusions defeat premises. The fixed feature set does not independently
test substitutions of that set.

## Historical scope_probe predictions

Use a separate synthetic decision per original at 2026-01-01T10:30:00Z.
Assume authenticated historical packages, receipts, mandate, prerequisites
and decision valid then. Hold the operation, target, use, reader,
packages, outer decision bytes and trusted digest, replay instant and
remaining host inputs fixed within each pair.

1. Admit the original for historical replay. Invoke its reader once,
   restricting specialist calls to descriptor inspection. Keep the result
   private until a refreshed check agrees on historical admission, full
   scope, decision digest and instant. Only that replay may use it.
2. Present the replacement at entry with the original decision. Expect
   only the request digest in scope to differ. Withhold admission before
   invoking any domain reader.
3. Recheck an admitted original start with the replacement at finish.
   Withhold release and discard the provisional result on this path.
   Never invoke the replacement under the old decision.

Require the expected nonempty product inspection on each path and retain
both scopes or their digests. A malformed request or missing capability
would fail to isolate substitution. Replacement predictions are
counterfactual. I found no discrepancy in the selected rows. These checks
cannot establish current authority or validate a real historical grant.
