# P · Multiple objectives without a scalar score

Use [composition](15.md), [vector semantics](16.md), [direction](18.md)
and [rule authority](25.md). Apply the [consumer comparison](../../docs/pareto.md).
Retain [composite discovery](../discovery/composition.md) with the
[dominance and preference checks](../discovery/orientation.md). All four
links are at revision 1. No empirical objective, utility or cutoff
is selected. This is a conditional extension of the reviewed partial order.

Use composite-orientation and composite-dominance for the unconstrained
order on explicitly oriented objectives. Our separate feasibility screen
precedes this order. Under composite-overlap review the meaning and
dependence of even apparently distinct coordinates. Under composite-offset
an additive construction can permit compensation. A hard constraint here
does not. A consumer must separately justify transforming a constraint
into an objective or collapsing axes into a score.

## One roster, two possible conclusions

Minimize cost and maximize quality. Require delay at most 10. The first
two entries in each tuple are objectives and the last is a guard input.

| ID | Cost | Quality | Delay |
| --- | ---: | ---: | ---: |
| a | 5 | 8 | 10 |
| b | 4 | 6 | 8 |
| c | 6 | 8 | 7 |
| d | 1 | 10 | [9,11] |
| e | 5 | 8 | 7 |

The [roster test](../../tests/test_frontier.py) shows a and e tie on all
objectives despite different acceptable delays. Both dominate c. Neither
dominates b, whose cost and quality are both lower. All three trade-offs
involving b remain visible. For d the guard is unresolved. With d omitted,
the frontier is a, b and e on the complete eligible subset only. If delay
is 10, d passes and dominates everyone else. If it is 11, d fails and
cannot be saved by its low cost. These completions defeat any definite
conclusion for the original full roster. Recheck evidence on each change.

For uncertain objectives require universally warranted weak inequalities
and a guaranteed strict gain on some fixed axis for dominance. Opposing
strict gains imply trade-off regardless of other axes. Equal reported
ranges need not imply equal realizations. When the rule cannot establish
a relation, preserve the unresolved pair and withhold the frontier.
See [interval and withdrawal cases](../../tests/test_pareto.py).
Stop at finite conditional comparisons. Reassess on changed scenario,
roster, dependence, uncertainty, evidence or rule. No statistical
equivalence, preference elicitation or decision recommendation follows.
