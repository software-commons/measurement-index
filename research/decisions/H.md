# H · Hierarchies and contributions

Apply [aggregation](06.md), [composite formation](15.md) and
[coordinate alignment](16.md). Use resource-boundary, resource-prorate
and resource-cpu at revision 1 with their original limitations.
See [allocation review](../discovery/allocation-pass.md),
[resource discovery](../discovery/resource.md) and the clock check below.
No experimental workload or actual cost is inferred.

## Four relationships

* Containment describes what falls inside a boundary. A process CPU
  clock and the CPU clock of one included thread can observe overlapping
  work (resource-cpu). Never add both as disjoint work. Require explicit
  alignment, periods, units and coverage, even when each is well measured.
* Computation links a result to its necessary inputs. Reusing a reference
  or coefficient in two calculations creates no extra observed event.
* Allocation assigns exact fractions of a source amount. Distinct slices
  may share an event. Preserve the beneficiary, fraction, residual,
  valuation and origin. The prorating example illustrates a possible
  staged assignment without selecting its basis.
* Contribution identifies which slices actually enter an operation.
  Choose the target independently. Require a justified additive axis
  and check containment, overlap and omission as in resource-boundary.
  Some components are descriptive only. A subtotal is a view of its
  contributing atoms and cannot itself supply a new charge.

## Reconstruction

In [event allocation](../../docs/event-allocation.md), each event has
one amount and nonnegative fractions summing to one including its
residual. Hence the sum of its positive slices equals the amount
even for a credit. For each ordered group, expand every earlier member
and require pairwise disjoint support. By induction the resulting sum
visits each leaf exactly once. Disjoint alternative decompositions
covering the same target therefore agree in exact arithmetic. Incomplete,
unverified or nonadditive inputs cannot establish such a total.

For charges 10 and 5 split 3/5 and 2/5, one group receives 6 and 3
and the other 4 and 2. The parent is 15 under either decomposition.
Adding 9 and 6 again to the parent repeats every slice. Charging just
9 leaves two uncovered. Cost cancellation cannot erase a missing slice.
[Crossing tests](../../tests/test_hierarchy.py) independently compare
the atom sets for choices of up to three parts, including parent and
descendant, displays with equal coverage and cases without permission
to add. Separate groups may intentionally overlap. Only a disjoint
selection may enter this sum. This does not authorize aggregation of
stocks over time, elapsed overlaps, rates or subgroup quantiles.

## Clock boundary check

On 2026-12-29 at 08:49 UTC reopened the [5.07 manual](https://www.man7.org/linux/man-pages/man3/clock_gettime.3.html)
on both CPU IDs and the version footer. Checked references to the process
clock identifier in [clock_getcpuclockid](https://www.man7.org/linux/man-pages/man3/clock_getcpuclockid.3.html)
and the thread counterpart in [pthread_getcpuclockid](https://www.man7.org/linux/man-pages/man3/pthread_getcpuclockid.3.html).
They are related interface checks only. Keep the original POSIX access
limitation. Neither interface names nor a common time unit establish
a complete partition. Stop at this scoped attribution and conditional
reconstruction. Reassess on changed clocks, event identity, boundary,
valuation or membership. No platform-wide timing guarantee follows.
