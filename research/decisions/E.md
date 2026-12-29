# E · Resource boundaries and cost per outcome

Use [pooling](06.md), [composites](15.md) and [orientation](18.md).
Retain the [resource discovery](../discovery/resource.md),
[assignment review](../discovery/allocation-pass.md),
[resource lead dispositions](../discovery/resource-leads.md) and
[clock boundary check](H.md). All seven links are revision 1.
The [transaction example](../../tests/test_transaction.py) is synthetic.
It contributes no downstream qualification or empirical price.

## What enters the numerator?

Identify resource, quantity, unit, meter, period, subject, workload,
beneficiary, accounting axis and scope. Elapsed time, occupied capacity,
active work and cash paid are distinct. A process clock can include a
thread's time (resource-cpu). Do not add both. Require split and merged
charges to agree for a disjoint exhaustive partition on an additive
axis with unchanged valuation. Two simultaneous workers for one hour
can supply two worker-hours in one elapsed hour. Their time alone
reveals neither price nor opportunity cost. The two resource leads
motivate challenges without selecting a platform, clock model or score.

Under resource-boundary, resource-assignment and resource-prorate
distinguish source charges, directly traced shares, modeled allocations,
residuals and overhead. Check that each charge enters once. Reconcile
positive fractions and any remainder to one, including credits under
the signed convention. For a shared bill of 100 with 20 and 30 assigned
to two successes, 40 to a failure and 10 to administration, total cost
per success is 50. The success-only slices give 25 for a different
numerator. Recovering the total does not validate share assignments.

Under resource-basis declare currency, price date, base period, conversion
and rounding, with evidence for any exchange or inflation adjustment.
Neither a currency label nor coincident digits authorizes conversion.
Under resource-extrapolate and resource-revise keep actual inputs separate
from modeled, extrapolated, opportunity and counterfactual costs.
Preserve the old estimate and source pins on revision. The inner
[ledger](../../docs/event-allocation.md) can reconcile a mixed scenario
by origin. Its total must never be read as an observed result. Inspect
the outer [cost assessment](../../docs/outcome-cost.md) and require a
conditional per-outcome value and the intended origin before use.

## What enters the denominator?

With one charge of 100, 100 attempts and 80 completed opportunities,
the all-exposure rates are 1 per attempt and 5/4 per completion.
A repeated observation is not another opportunity. The fixture's
[same-label rule](../../docs/context.md) rejects substitution even if
a future dataset gives equal rates. It checks resolved labels only.
The host must independently warrant common pricing, period, exposure,
measurement, protocol, beneficiary and target before interpreting
a comparison. Unknown price year blocks real-price use.

Replacing the bill by disjoint 60 and 40 bills leaves 5/4 unchanged.
An unknown second amount leaves a known subtotal of 60 and no rate.
A counterfactual 40 cannot supply the missing observed amount.
A supported closed exposure with no successes has an undefined rate.
Pending membership, omitted charges or unresolved valuation withhold
the result. See the [original challenges](../../tests/test_outcome_cost.py).
Stop at this bounded calculation and accounting argument. Reassess for
changed boundary, price basis, classification, method or evidence.
No market rate, causal attribution or preference follows.
