# Evidence decisions for ten series profiles

The [mathematical review](series-models.md) covers quantities, budgets,
membership and order. The [context review](series-context.md) covers
binding, history, access, mappings, traces and release differences.
The [table](series-science.psv) combines the two 112-row sheets in
control ID order. Keep the 224 case decisions distinct from the
[fresh execution](control-reexecution.md). The reviewers checked
evidence roles. Grant examples cannot confer permission.

Seven assignments require a narrower reading. For quantity-R1 the
local amount signature permits addition. Transfer only the positive
rescaling argument. Provenance of repeated use does not make quantities
additive. Unit conversion paths remain inside a compatible connected
component. For membership-I2 and U2 evaluate both completions of the
one pending member. Only the resulting set and the complete universe
enter the share calculation. Retain the pending operand itself.

For order-G1, G2, G3 and G8 all possible guard readings lie in [1,3].
On this support the intersection of the upper guard with the support
is [1,2]. The bounded containment result therefore applies. Check
the lower boundary for openness and retain a mixed outcome when both
pass and failure are possible. Never extend this reduction to an absent
reading or a new support without proof.

Reproduce from the [series packet](series-dossiers.md), [register](operation-reconciliation.md)
and [projection review](projection-review.md) with byte-preserving stdout.

```powershell
python -B -m research.series_assessment ../proposal-baseline/series.json ../operation-reconciliation.json ../projection-review.json > ../series-assessment.json
```

Find each original proposal and receipt via its key in the register.
A decision applies only to the recorded model, conditions and version.
Reassess changed premises. No active selection or approval follows.
