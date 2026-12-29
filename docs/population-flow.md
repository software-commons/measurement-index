# Accounting for changes in membership

Pass the [flow](../schemas/domain/population-flow.schema.json) bytes,
their independently expected canonical digest and the exact
[population](populations.md) bytes to measurement.flow.reconcile.
Retain both inputs with the result. The population digest binds
the frame, predicates, proportions, labels and observations.
The flow adds an ordered view of all declared sets. Start with
all planned opportunities included in the universe. Give each stage
one immutable rule with the corresponding local rule name as its ID.
Use distinct names for different revisions within one frame.

Give every opportunity at every stage a reason for its current
classification, including unresolved and unchanged membership.
Use the pinned evidence record to resolve reasons, closure, membership
decisions, protocol, observation history and rule implementations.
The host checks support, chronological consistency where required and
completeness relative to the design. A rule name does not execute a
predicate. The program cannot discover an omitted source opportunity
or detect a false reason from the projection alone.

Every adjacent pair of classifications produces counts indexed by
prior/current state. Absent cells count zero within the declared frame.
Reconcile IDs by reading the included and pending sets in the returned
frame, taking the complement as excluded. Report order need not be
chronological. A valid unsuccessful observation can reenter the valid
set after exclusion from success. If a particular design requires
nesting, check that requirement separately before use. An open frame
still permits a descriptive reconciliation of listed IDs only.

See [example](../research/flow_example.py) and [checks](../tests/test_flow.py).
Require at least one stage. Missing, repeated or extraneous classifications,
incomplete reasons and inconsistent pins are malformed. Unsupported
profiles and capacity limits fail separately. In addition to population
limits allow at most 4096 stages and 65536 stage by opportunity cells.
No permission to pool, infer independence or publish follows.
