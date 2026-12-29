# Reconciling finite event amounts

Development profile. Call `measurement.accounting.reconcile(raw, expected_digest, system_bytes)`
using a [request](../schemas/domain/event-allocation.schema.json) pinned by
canonical Commons Engine digest and its pinned unit system.
[Synthetic cases](../tests/test_accounting.py) exercise the boundaries.

Use already aligned additive amounts in an absolute unit of the indicated
kind on one axis, resource, subject, period, scope and meter. Exclude rates,
stock over successive periods, quantiles, shifted levels and inclusive
subtotals treated as additional atomic events. Resolve valuation, rounding,
pricing, modeling assumptions and conversion upstream. Preserve their
revisions. Signed amounts allow credits.

The owner supplies one equality token and one pinned record per atomic
event. Collapse aliases before binding. Duplicate record identities across
revisions and identical event digests are rejected. Different labels and
receipts cannot prove disjointness. A document containing many events needs
individually identifiable records. Sharing inputs across derivations preserves
their identity. The group graph represents containment only.

Pin identity, additivity, allocation, valuation and coverage decisions by
ID, revision and digest. External verification must establish disjointness
of the events and applicability of these decisions. Unknown additivity
gives insufficient support. Prohibited aggregation is incompatible. Neither
returns a subtotal. Use conditions-met only with a justified decision for
the specified axis. No amount computed here acquires evidence approval.

## Conservation

Give each positive share a unique slice label and a beneficiary. Supply
a residual with its own label, reason and nonnegative fraction even when
fully allocated. A zero residual cannot be charged. Multiply each amount by
exact shares and a remainder whose fractions together must sum to one.
For a charge of 10, allocating 3/5 and 1/5 leaves 2 uncovered. Charging
the residual along with those shares reconciles 10.

Groups refer to earlier groups, events and slices. Names cannot collide.
Each event expands to all its positive slices. Check disjointness on
expansion, so charging a parent and descendant or recombining overlapping
views fails. Separate views can share members. Disjoint union conserves
the sum by induction on the ordered groups. An empty group has empty support.

Decision and event references share an identity space. An ID and revision
must have one digest across the request, including uncharged events.
The target names the requested boundary. Parts must lie within it.
Compare target_slices and part_slices to inspect the structural containment
and contribution sets even when the arithmetic is withheld. An uncharged
alternative grouping is a view of the same atoms. It supplies no new cost.
See [nested reconstruction](../tests/test_hierarchy.py). Set
difference gives uncovered slices even when their values would cancel.
Missing source amounts retain reasons for each positive slice. The known
subtotal includes charged, known amounts only, broken down by origin in
`by_origin`. The `origins` list describes the entire target. Mixed estimates
retain all origins. Open frames, uncovered slices and missing amounts
suppress the total. Never substitute a known subtotal for that value.

Keep the pinned request for replay. Limits are 4096 events, 4096 slices
including residual labels, 4096 groups and 4096 members per list. Group
references plus expanded group sizes may total at most 65536. Unit graph
and exact arithmetic budgets apply. Unrecognized operations and exceeded
limits raise UnsupportedOperation. Contradictions, duplicate charges and
malformed requests raise DataError.
