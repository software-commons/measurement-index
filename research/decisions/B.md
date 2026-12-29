# B · Reusing historical observations

Apply the [reliability](12.md), [comparison](14.md) and [authority](20.md)
decisions together. Use prov-influence, prov-revision and timing-events
at revision 1 with their original limits. See [lineage](../discovery/lineage.md),
[authority challenge](../discovery/authority-pass.md), [timing](../discovery/timing.md)
and [historical citation and challenge pass](../discovery/comparability.md).
This is an MI-1 design judgment. No real observation is cleared for reuse.

## What must survive an edition change?

Revising a release or reading its archive does not establish which
observations influenced a calculation. Preserve exact input dependencies.
Keep release identity, observation identity, compatible software, faithful
replay, experimental compatibility and current authority separate.
Historical replay uses its original pins even when current approval
has expired. Require a fresh review for the intended use and direction.

Under [the release pair](../../docs/historical.md) bind both owners,
datasets, editions and digests to the [ordered assessment](../../docs/reuse.md).
Require supported relevance and matching judgments covering all material
circumstances. For example, let request, dispatch and completion occur
at 0, 0 and 4. Both possible start rules give 4. Moving dispatch to 1
with completion still at 4 gives 4 versus 3. If the method requires
request, a documented switch to dispatch without a bridge defeats that
contrast even if the archived method pin was unchanged. An unavailable
protocol leaves it unresolved. If a new meaning is required and
unknown, withhold interpretation.

## Uncertainty and direction

For a justified forward map with estimate 51 and bounded residual
of ±2, a use requiring guaranteed exceedance of 50 has insufficient
evidence. A use requiring guaranteed exceedance of 48 passes the
numerical condition since the lower bound is 49. Strict exceedance
of 49 cannot be guaranteed at equality. This assumes a hard bound.
A standard uncertainty alone does not give it. Neither successful
mapping nor permission to compare decides a threshold question.
Only approve the bridge for a use whose requirements are met,
including support for its domain, direction, dependence, uncertainty
model and limitations. Never infer a reverse mapping.

[Pair challenges](../../tests/test_historical.py) and [inner challenges](../../tests/test_reuse.py)
exercise release substitution, missing support, ambiguous ownership,
equal methods under incompatible protocols and unrecognized meanings.
Stop at conditional assessment. No instrument equating model, universal
cutoff or live consumer integration is required. Reassess affected uses
for changed requirements, counterexamples, inputs, release pins,
bridge assumptions or withdrawals.
