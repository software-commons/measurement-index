# Elapsed time on a uniform grid

Call measurement.grid.support with [request bytes](../schemas/domain/elapsed-grid.schema.json)
and the independently expected canonical digest. See the
[synthetic record](../research/grid_example.py). Supply a positive
rational step in the pinned unit and nonnegative whole ticks in
canonical rational form. Pin the common clock, event window,
protocol, observation receipt and alignment evidence. For
floor-endpoints supply the difference of the two floor indices.
For floor-duration supply the floor index of the elapsed duration
from zero. Both presume nonnegative elapsed time, a uniform ideal
clock, no drift, no reset and no additional errors.

Retain both readings where applicable, the stage, origin, scale,
event identities, alignment, suspension behavior, detection,
calibration and actual uncertainty in the underlying evidence.
An unknown profile or rounding rule is unsupported. Bad pins,
extra fields or invalid ticks are malformed. A successful return
includes the request digest and a conditional interval only.
It does not establish the clock model or alignment.

For a [limits comparison](observation-limits.md) use bounded availability
and partial support. Bind the receipt for that projection to this
request and report, with the matching target, unit, events, clock
and protocol. The host must verify that correspondence, alignment
and error model before supporting any comparison. Retain unresolved
premises when evidence is missing. If other errors matter, establish a
separate joint bound or decline the interpretation. Keep the recording
grid distinct from a statistical confidence interval and from a
detection threshold. See [derivation](../research/decisions/22.md).
