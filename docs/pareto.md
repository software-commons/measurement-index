# Guardrails and Pareto comparisons (development)

Use [the schema](../schemas/domain/pareto.schema.json) and measurement.pareto.assess with canonical Commons Engine bytes, their expected digest and reviewed host decisions. The input is one finite comparison of 2–64 alternatives on 1–64 named axes. Preserve each immutable subject revision and its evidence. Every vector must contain every axis, with explicit typed states and reasons for unavailable values. No sampling, imputation or dropped columns. The domain owns the measures. The consumer owns the ordering, scenario and constraints.

## Evidence and feasibility

Each axis pins a measure, unit and description of its mathematical direction. A separately supplied preference minimizes or maximizes the recorded coordinate or uses it only for a constraint. Never derive desirability from a sign, name or unit. At least one objective is required. Any axis may have a guard. A constraint-only axis must have one.

For the entire request obtain current, externally reviewed decisions at binding(request digest, premise). Check the following before calculating guards or orders.

| Premise | Required scope |
| --- | --- |
| roster | All expected alternatives, eligibility before guards, distinct identities, complete scenario and axes |
| scope | Downstream evidence, population, method, protocol, observation and applicability for each value or gap |
| orientation | Authorization and meaning of each consumer preference in this scenario |
| compatibility | One comparable basis per axis across all included alternatives, including conversions and admissible ordering |
| uncertainty | Warrant for exact values or the supplied rational support sets and the conservative comparison rule, including dependencies |
| guards | Independent justification for the named rules, bounds and endpoint inclusion or explicit review that none apply |

Reject an excluded comparison. Otherwise retain unsupported interpretation ahead of unresolved or conflicting evidence. These outcomes supply no frontier. Validate the exact pins and recheck withdrawals and expiry at use time. The package cannot assert its own approval.

A guard passes when every allowed realization of a value is in the declared guard set. Disjoint sets fail. Partial overlap or absent information leaves the guard unresolved. Screen each alternative first. A failed guard disqualifies it even with an unrelated gap. An unresolved guard or missing axis otherwise leaves it incomplete. Preserve each failed or unresolved guard and every gap. When fewer than two alternatives remain, report the constraint violation or incomplete assessment without a comparison.

## Partial order

The [interval rules](observation-limits.md) act on exact values or independently warranted sets. They compare all pairs of possible axis values. Do not substitute confidence intervals for certain bounds. Correlation constraints may restrict possible combinations further. This conservative profile does not exploit them.

For each surviving pair record every objective order. A weak advantage on all objectives with a guaranteed strict advantage on at least one establishes dominance. Closed intervals meeting at an endpoint can permit a tie there. If either touching end is open, the separated sets cannot tie. Strict gains in opposing directions establish a trade-off. Equality requires equal singletons on all objectives. Other combinations remain unresolved. Keep all pair results but withhold a frontier if any pair remains unresolved.

With a resolved set of comparisons, retain every candidate that no included peer dominates. Preserve ties. Name the basis and omitted alternatives. When any omission is incomplete, the complete-case frontier is conditional and the overall evidence remains insufficient. The frontier describes the supplied roster only. It does not select a winner.

In the [guard example](../research/pareto_example.py) alternative d has the lowest cost and highest quality but misses the deadline. Alternative a meets the deadline exactly and dominates c. Alternatives a and b trade cost against quality. Making d's deadline unknown leaves the same complete-case frontier but changes the overall assessment. Removing the deadline would change the comparison and invalidate the prior approvals.

## Separate composite example

The [synthetic method](../research/composite_example.py) builds a typed quantity program from two distinct level axes. It subtracts each reference minimum, divides by the corresponding reference span, then weights and sums the two dimensionless coordinates. The contract of that example explicitly allows compensation. Arithmetic is conditional and the synthetic evidence pins confer no scientific authority.

For (8,2) and (2,8) with both ranges from 0 to 10, equal weighting gives 1/2 each. Giving the first component weight 3/4 yields 13/20 and 7/20. Reversing the weights reverses the order. Changing the first reference maximum to 20 gives 3/10 for the first alternative under equal weights. Reference limits are inputs. A zero range is undefined. Do not silently clamp later observations to a historic range. In an actual use verify reference populations, scale, component overlap, dependence, weight basis, sensitivity, uncertainty and justification for compensation. Neither the arithmetic nor the example grants that approval. See [research limits](../research/discovery/composite.md).
