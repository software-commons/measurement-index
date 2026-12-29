# Endpoint change

Development operation `measurement.change.change` takes the [request](../schemas/domain/change.schema.json),
its canonical Commons Engine digest, a [history](history.md), a directional
[assessment and rule](reuse.md), a unit system and keyword argument
`understood` containing host-resolved meanings. See the [examples](../tests/test_change.py).

Supply two distinct states of one subject. The assessment must bind the
same history twice in baseline-to-end order for the exact requested operation
and use. Subject, method and population must be relevant. Each endpoint
binds its observation and an exact projection for extracting or converting
the reading to the common coordinate system. An unavailable reading retains
its state and reason. A repeated observation with the same projection cannot
supply two different readings.

Projections, continuity evidence, bridge and uncertainty references,
exposure evidence and the assessment's evidence, bridges and uncertainty
share one namespace. Use a single digest per fully qualified identifier
and revision across these fields. Conflicts invalidate the whole request,
including when a gap would otherwise prevent a numerical answer. History
records retain their separate reference kinds.

The continuity record covers the entire added ancestry, including merged
contributions. Review interruptions, resets, population changes, protocol
changes, interventions and calibration before declaring continuity. A
break blocks comparison. If any parent-to-child edge added since the
baseline changes population or method, even temporarily, an unqualified
continuity assertion is insufficient. A bridge needs separate mapping,
evidence and uncertainty pins. Endpoint compatibility remains mandatory.
This operation expects already aligned readings and does not perform a
scientific review of their extraction, conversion or continuity.

## Results

| Operation | Computation | Condition |
| --- | --- | --- |
| delta | End minus baseline | Common interval or ratio coordinates |
| relative-change | Delta divided by baseline | Ratio scale, meaningful zero and nonzero baseline |
| rate-of-change | Delta divided by actual exposure | Positive amount in a named absolute unit with pinned evidence |

An exact zero baseline makes relative change undefined. Exposure can differ
from wall time. Specify its scope and use in the underlying method. Units
are reported as a difference, a dimensionless ratio, or a difference per
exposure unit. Report fractions directly, without multiplying by 100.
A fall from 4 to 1 over two exposure units gives −3, −3/4 and −3/2
respectively. Neither desirability nor a causal explanation is inferred.

Unsupported interpretation takes precedence, followed by a material
exclusion or break, then remaining evidence gaps. No numeric result is
issued for these cases. Invalid inputs raise DataError. Unsupported
profiles, scales, operations and capacity limits raise UnsupportedOperation.
A result always retains its conditional status and assessment. A numerical
endpoint change cannot establish uninterrupted retention, a trend across
all checkpoints, statistical independence or a durable treatment effect.
