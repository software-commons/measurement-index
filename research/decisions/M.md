# M · Ordered pairs and period effects

Use the [exact matching profile](../../docs/matched.md) with the
[inference](08.md), [experimental](13.md), [comparison](14.md)
and [transfer](23.md) judgments. Reuse the [design and contrary
checks](../discovery/experimental.md) and [causal limits](../discovery/inference-scope.md).
No new estimator or treatment effect is claimed.

Use design-pair, design-block and design-balance revision 2, keeping
revision 1 superseded. Require natural correspondence for the stated
target and preserve block and replication identifiers. Vary treatment
within the declared block. In the selected complete design one of each
arm per pair gives equal counts within each block by summation. The
converse fails. Swapping the comparators for tasks A and B preserves
both counts while destroying the exact task match. An absent task or
missing mate cannot be repaired by balance. For this profile require
every exact control to be known and equal, with independently verified
membership, assignment, correspondence and environment. A mismatch
warrants exclusion only under the relevant premises.

Record the permitted differences in the pinned protocol. Check period,
order, prior interventions, exposure, carryover and washout even when
they are absent from the exact equality keys. For same-period matching
use period as an additional control and verify its consistency with the
unit map. In a crossover, check the authorized sequence separately.
Treat a missing justification of equivalence as insufficient. Reject a
known material violation. Never silently add a tolerance.

Suppose the measured response is baseline plus treatment increment t,
plus period-two increment p, plus residual c in period two if treatment
came first. With one subject in each sequence the treatment-minus-control
contrasts are t − p − c and t + p. Their unweighted mean is t − c/2.
With t = 2, p = 3 and c = 6, the contrasts are −7 and 5 and the mean
is −1. Even perfectly balanced sequence counts need not recover the
increment. No assumed absence of carryover follows from a schedule.

Keep inference-overlap and inference-assignment revision 1 within their
attributed setup. Matching on a measured covariate cannot establish
conditional independence from potential outcomes. A retained subset
cannot establish overlap for omitted strata. Require the actual target,
assignment and identification arguments, warranted transfer and an
appropriate dependence model. Do not interpret multiple contrasts as
independent replications. The [pair tests](../../tests/test_matched.py)
and [period and permutation tests](../../tests/test_pair_order.py)
exercise the distinction. Reopen for revised evidence or protocol,
counterexamples or changed matching semantics. Partial matches, fitted
corrections and causal conclusions exceed this conditional check.
