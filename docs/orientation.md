# Direction relative to a reference

The [reader](../measurement/orientation.py) combines order and membership
tests on [declared supports](../schemas/domain/orientation.schema.json).
It asks which side of an exact reference the observation can occupy,
how the interpreted property compares with its value at that reference,
and whether the support lies in a separately supplied region.

Pin the measurement, coordinate unit, interpretation, region and use.
The host must resolve these references and validate that the specified
shape applies over the entire support. Supply the canonical digest
independently and include the exact request digest in the set of
understood interpretations only after these checks. The bytes cannot
authenticate their own semantics. This is a conditional mathematical
description. Authority for use or preference stays with the consumer.

## Signs

For coordinate x and reference r, the sign describes g(x) compared
with g(r) for the declared interpretation g. Only the following strict
relations to the anchor are assumed. No global ranking between arbitrary
points follows. At r the sign is zero.

| Shape | x below r | x above r |
| --- | ---: | ---: |
| increasing | −1 | +1 |
| decreasing | +1 | −1 |
| peak | −1 | −1 |
| trough | +1 | +1 |

For example, g(x) = −(x−r)² has a strict peak. Two points on opposite
sides can give the same interpreted value. Reporting the larger coordinate
as a larger response fails. Plateaus, multiple extrema or unrecognized
rules need a separate interpretation. The shape supplies no utility.

The three disjoint positions exhaust the ordered line. Retain a position
unless the interval relation proves it impossible. Report a sign only if
all possible positions give the same sign. Membership is true for an
included support, false for disjoint sets and unresolved for partial
overlap. The two answers can be independently unresolved. A partial
answer cannot confirm a disputed comparison. Unavailable observations
without any support must remain gaps outside this calculation.

## Axis reversal

For y = c − ax with a positive, y − (c − ar) = −a(x − r).
Relative position reverses. Swap increasing and decreasing annotations
and retain peak and trough. Reverse the region endpoints with their
inclusions. Thus membership and interpreted signs survive while displayed
order changes. On y = 13 − 2x, [3,7) becomes (−1,7] and 5 becomes 3.
For example, x=6 is inside, yet its transformed y=1 is outside the untransformed
region. See [tests](../tests/test_orientation.py).

A reversal with a new orientation is a new interpretation contract.
It is not an increasing ordinal transformation under an unchanged rule.
Use separate consumer evidence for any [objective comparison](../measurement/pareto.py).
Neither membership nor a positive sign permits declaring a winner.
