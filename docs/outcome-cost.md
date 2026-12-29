# Total expenditure per qualifying outcome (development)

Use [the request grammar](../schemas/domain/outcome-cost.schema.json) with measurement.outcome_cost.assess. Supply canonical request bytes, their expected digest, the exact [ledger](event-allocation.md), [unit system](units.md) and [population](populations.md) bytes, and externally established decisions. The ledger digest binds its unit system. The population digest binds the exact frame, eligibility and opportunity sets. The request pins both plus the question, period, accounting boundary, denominator, opportunity mapping, price basis and uncertainty policy. See the [research log](../research/discovery/resource.md) and [synthetic example](../research/outcome_example.py).

## Boundary

Select one named population proportion. Its denominator lists exposed opportunities. Its numerator lists the qualifying outcomes and must be a subset of that exposure. This operation divides the total cost of **all exposure** by the count of **qualifying opportunities**. A conditional average of expenses attributable only to successes answers a different question. Repeats recorded under one opportunity do not increase the count.

Use a complete single-resource ledger for this exposure, expressed in the requested quantity and unit. A beneficiary identifies an exposed opportunity or the one declared overhead pool outside the opportunity namespace. Supply a pinned explanation for every exposed opportunity without a charge. An explicit zero amount can also establish a zero charge. An empty ledger is only meaningful with independently justified zero expenditure, full closure and explanations for all exposed opportunities. Empty data cannot prove those conditions.

Reconcile every share of every event, even if the supplied accounting target names only a subgroup. Each amount is multiplied by its conserved allocation fractions. Disjoint expansion and zero residual imply the sum over all charged slices equals the sum over all events. Repeated slices fail before division. Any positive residual, unaccounted attempt, missing amount, omitted share, open population or unresolved membership prevents an exact answer. Preserve the conditional ledger and known subtotals for inspection.

Observed expenditure may consist of measured and billed amounts with no repeated underlying event. Derived, modeled, extrapolated and counterfactual ledgers each require their own origin and separate assessment. Mixed bases require separate reconciliation or another justified method. Distinguish actual inputs to a projection from the projected result. A valid unit conversion alone cannot establish price, date, meter or accounting compatibility.

## Review and result

Use binding(request digest, premise) with current host decisions. Frame and exposure reviews establish closure, period, eligibility and selection. Outcome-rule covers the actual classification, including any outcome supported outside the observation table. Mapping covers the uncharged reasons and shared identities. Events, allocation and additivity cover atomicity, nesting, residuals, overhead and absence of missing or duplicate items. Valuation covers quantity, currency or other resource, unit, prices, credits and dates. Origin and uncertainty reviews establish evidential basis and limits of precision. All are required. Recheck after withdrawal or a change in any input.

An exclusion, prohibited combination or conflicting cost basis gives incompatible. Unsupported premises block interpretation. Missing evidence prevents numerical output. A supported complete frame with no qualifying outcomes gives undefined. Otherwise return the conditional exact ratio with the input unit per qualifying opportunity, counts, origin labels, reviews and underlying reports. Do not infer significance, independence or desirability.

For the example, three attempts share a bill of 100 credits. Deliveries a and c receive 20 and 30. Failure b receives 40. Administration receives 10. The two successes yield 50 credits per delivery. Charging only the successful slices yields 25, which fails this boundary. A replacement invoice requires a new request and review.
