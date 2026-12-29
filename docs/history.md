# State history and inherited charges

Development operation `measurement.history.trace(raw, expected_digest)` validates
a [history](../schemas/domain/history.schema.json) pinned by its canonical
Commons Engine digest. A single subject and clock govern the record.
Reference the complete clock basis including unit, epoch and alignment.
[Examples](../tests/test_history.py) use only synthetic records.

Each state pins a subject revision, observation, measurement method and
population. State IDs identify occurrences. The same artifact can be observed
again. Neither a repeated observation nor a changed actor establishes a new
independent replication. Each transition identifies the actor, role, transition
record, ordered intervention references, start, resulting state time and
charge tokens. Bind the full actual exposure and any interruptions in the
transition record. The enclosing time interval by itself need not equal
active exposure.

The first state is the root. Every later state points to earlier states with
their exact revision records. These links specify inherited state. They are
separate from observation read events, computational dependencies and evidence
that a revision retains substantial content. See the [terminology study](../research/discovery/lineage.md).
A transition may only start after or at completion of all predecessors.
Require an explicit reconciliation record for multiple predecessors.
Distinct successors can share a predecessor. Their array order is topological
and need not indicate relative time on parallel branches.

For state x let A(x) include x and every reachable predecessor. Baseline b
must belong to A(end). Report A(b) as inherited and A(end) minus A(b) as
added. Visit each state just once per traversal. An assigned charge token
has only one owning transition across the document. This ensures a shared
prefix cannot contribute twice. The [allocation reader](event-allocation.md)
can reconcile the reported tokens against a separately pinned event basis
after identity and allocation review. An unlisted cost is not proved zero.

A merge can import work that began before the chosen baseline. Added support
is defined by ancestry, not a clock window or a unique path. The report
lists forks in the complete document, joins in the selected history,
observation references and charges for added states. It makes no scalar
change, independence, admissibility, performance or persistence claim.
Keep the complete history with the result for replay.

Invalid pins, cycles, duplicate charges, reversed time and disconnected
endpoints raise DataError. The history supports 4096 states and 65536 links
across predecessors, charges and interventions, with up to 4096 charges
per transition. Exact scalar limits apply. Unsupported profiles and capacity
limits raise UnsupportedOperation.
