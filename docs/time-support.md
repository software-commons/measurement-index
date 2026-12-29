# Occupancy, span and resource effort

The development operation `measurement.temporal.coverage(raw, expected_digest)`
accepts one [time support document](../schemas/domain/time-support.schema.json)
pinned by canonical Commons Engine digest. See the [synthetic examples](../tests/test_temporal.py).

Use only already aligned, exact, positive-length intervals [start, end) on one
clock, in one time unit, in one period and scope, for one activity definition and
one kind of resource. An event token identifies one resource interval. Split
multi-resource events into distinct supports before use. Repeating a token
requires identical revision, resource and endpoints. Resource identities must
be canonical across the scope. The same resource cannot contribute twice at
the same instant. A new resource name alone cannot justify a second charge.

The caller supplies local references to evidence for coverage, identity and
the rule allowing equal resource-time contributions. This operation cannot
verify those premises. For example, an enclosing request including idle
time does not establish continuous active work. Do not combine its evidence
with active intervals in this profile. Differently weighted resources, stock
levels, censored endpoints and costs require other rules.

Sort by start and end. Coalesce each touching or overlapping interval with
the current tail. Earlier closed components end strictly before that tail
and cannot intersect a later start. Thus each retained component contributes
its length once. Occupied time uses all intervals together. Effort sums those
unions separately per resource in sorted resource order, expressed in
resource units times the declared time unit. Span runs from the first known
start to the last known end including gaps and is absent for empty support.
For two workers on [0,6) and [4,10), occupancy is 10 and effort is 12.
A single worker covering both has effort 10.

The report retains the basis, merged supports and per-resource contributions.
Missing event tokens require reasons and yield insufficient support for a
total. Known figures then describe only supplied intervals, including empty
unions of zero. Complete results remain conditional on the declared basis.
The combined event and missing count may not exceed 4096. Scalar arithmetic
and identifier bounds apply. Invalid structure, pin mismatch and conflicting
identities raise DataError. Unsupported profiles and capacity limits raise
UnsupportedOperation. Preserve the pinned record for replay.
