# A · Additivity on a declared axis

Apply [04](04.md), [05](05.md), [06](06.md) and [15](15.md).
Use resource-boundary, resource-assignment and resource-prorate
revision 1 within their documented cost settings. Reuse [cost discovery](../discovery/resource.md)
and the [edition and citation screen](../discovery/allocation-pass.md).
Use the [two additional leads](../discovery/resource-leads.md) to
challenge partition sensitivity only. Exclude platform and calibration
claims. No elapsed duration is recovered from an event count.

## Conditions

Pin the quantity, resource, unit, valuation, period, coverage,
identity rule and aggregation axis. Require an additive quantity
with a meaningful zero over a verified finite partition. A stock of
4 in each of two distinct, disjoint bins gives 8 at a common instant.
The same bin holding 4 at both endpoints does not thereby contain 8.
A change of zero can destroy the summation law. Costs across alternative
scenarios need not represent jointly incurred expenditure.

Assign each amount m to fractions summing to one including the residual.
Summing m times each fraction recovers m by distributivity, including
for credits. By induction, adding disjoint sets of these slices preserves
the sum. If B is an identified subset of A on that same basis,
subtracting its sum yields the remainder. An unrelated subtotal of
the same size cannot establish B's membership. A credit can make a
known subtotal greater than the eventual total. Record coverage even
when numerical amounts cancel. Direct, causal and prorated assignments
require the appropriate warrant. Neither conservation nor a numerical
tie establishes the right basis. See [event accounting](../../docs/event-allocation.md).

## Challenges

* Replacing [0,10) by adjacent pieces at any interior cut preserves
  occupied duration. Adding [2,4) on a distinct worker gives 12
  worker-time units and still 10 occupied. The same worker would give
  10 under union per worker. Distinguish this from an asserted sum of
  task charges. Duplicating an identical interval reference leaves
  union unchanged. Duplicate charging is rejected. Require separate
  evidence for overlapping or nested resource identities.
* The [refinement challenge](../../tests/test_partition_invariance.py)
  uses 29 exact cuts. Splitting a ten-unit amount in proportion to
  duration at constant unit price keeps the 3/5 allocation at 6.
  A fixed fee per recorded piece or separate rounding can violate
  invariance. Hold useful work fixed and challenge these policies before
  merging. [Hierarchy checks](../../tests/test_hierarchy.py) exercise
  alternative views. Unknown coverage precludes a complete total.
* For disjoint groups of sizes a,b > 0 with zero and full success,
  the pooled rate is b/(a+b). The equal-group average 1/2 agrees
  precisely when a=b. Overlap destroys the partition premise.
  Require aligned numerator and denominator events, exposure and
  admissible estimator. Independence remains a separate question.

Stop at the finite support and allocation identities and documented
refusals. Reopen for a changed premise, axis, mechanism or conflicting
example. No real accounting choice or operation approval follows.
