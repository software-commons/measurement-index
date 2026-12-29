# Named coordinate operations

Development contract for deviations on declared real coordinate scales.
Call `measurement.linear.calculate(raw, expected_digest, system_bytes)` with a
[request](../schemas/domain/linear.schema.json) and a local unit system. Bind
the request by its canonical Commons Engine digest and the system by the
digest in the request. The evidence reference identifies the rule allowing
the operation on these quantities. The reader validates its structure only.
See [mixed-unit examples](../tests/test_linear.py).

The `axes` map binds each shared coordinate name to a unit. A vector entry
uses that exact unit. A map cell declares [row unit, column unit], interpreted
as their quotient. All units are for differences, with no application of
offsets. Convert upstream if necessary and keep the conversion evidence.
A covariance cell has product units and cannot be substituted for a coefficient
solely on the basis of a similar layout.

| Request | Inputs | Result |
| --- | --- | --- |
| component | vector and key | Named coordinate value with its unit |
| zip | left and right vectors with identical axes | Add or subtract corresponding entries, preserving axes |
| dot | One output row of coefficients and a vector | One output coordinate from the sum of coefficient times input |
| matmul | Left map from shared axes to outputs and right map from inputs to shared axes | Map from inputs to outputs |

For matrix composition each product has units (output/shared)(shared/input),
so the contracted coordinate cancels before summation. The dot operation
similarly has output units in every term. For example, coefficients 1/2 kg/s
and 5 kg/m applied to 4 s and 3 m give 17 kg under the stipulated linear
model. That arithmetic establishes no evidence for the physical model.
For arbitrary named axes a coordinate dot product also needs an explicit
pairing. A bare list of numbers carries no such rule.

All label sets must match exactly on contracted or paired axes. The reader
rejects missing keys, stray keys, inconsistent units and malformed values,
including those in unselected coordinates. It traverses axes by sorted name
and evaluates exact rational sums from zero. Each axis map has 1–64 entries.
Unsupported operations and exceeded budgets raise UnsupportedOperation.
Invalid requests raise DataError. Represent unavailable values with a
nonempty missing reason. An unavailable operand blocks the requested result
even for a zero coefficient. Reading one known component is allowed when
another is unavailable. All gaps remain visible by path.

Results are conditional on the declared mapping, scientific authority and
units. Keep the pinned request for source labels, roles and replay. No
desirability ordering, normalization, inference of independence or evidence
approval follows from these operations.
