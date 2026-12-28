# Exact rational core, draft 1

This is a scalar kernel for the Measurement adapter. It receives already typed operands from a caller that must check kind, unit, scale, basis, origin, domain, uncertainty and method. A numeric value alone never establishes scientific permission. Commons Engine handles common package and rule interpretation. No package selects code.

## Wire form

The [structural schema](../schemas/domain/rational.schema.json) admits exactly two decimal strings. Require ASCII digits and no leading zeros except for zero itself. Permit a minus only for a negative numerator. The denominator is strictly positive. Require greatest common divisor one. Thus zero has denominator one. An eighth is `{"numerator":"1","denominator":"8"}`. Validate both lexical forms before magnitude checks. Within capability check reduction before computation. Do not coerce numbers, booleans or strings containing decimal points. Handle tagged missing values outside this kernel.

## Scalar contract

Write the two inputs as a/b and c/d. The reader admits integer components and specified intermediate results with magnitude below 2^4096. Reject a larger magnitude with unsupported computation, even if later cancellation could make it small. Inspect syntax first. Do not attempt to establish coprimality beyond the reader limit. Do not report a structurally valid but unexamined number as semantically verified.

| Call | Ordered work | Result |
| --- | --- | --- |
| abs | One operand | Absolute numerator over b |
| add, subtract | Form ad and cb, then their sum or difference, then bd | Reduce that numerator over bd |
| multiply | Form ac then bd | Reduce ac/bd |
| divide | Require nonzero c. Form ad then bc | Move sign to numerator and reduce ad/bc |
| compare | Form ad and cb | Return integer −1, 0 or 1 by their order |
| power | Require integral exponent c with magnitude at most 4096. Reject zero to nonpositive powers. For negative powers take a reciprocal by division. | Start accumulator at one. Consume absolute exponent bits from low to high. Multiply accumulator by current base on a set bit. Square base only if more bits remain. |

Check intermediates in table order before reduction. Normalize signs and divide by the greatest common divisor after each rational call. No rounding, approximate equality, implicit unit conversion or floating point. A request uses one shared budget of 1,048,576 scalar calls. Charge one before dispatch, including failed calls. Power also charges each inner division, multiplication and square. Parsing, bounded primitive integer arithmetic, sign normalization and reduction do not spend additional scalar steps. Expression traversal and package limits are separate controls.

## Derivation and limits

For positive b and d, multiplication by bd preserves order. It sends a/b to ad and c/d to cb. This gives the comparison and additive rules. Multiplication follows by multiplying numerators and denominators separately. Exchanging c and d in the second factor gives division only if c is nonzero. In powering, the accumulator times the current base raised to the remaining unsigned exponent is invariant. Removing a low bit transfers one factor for an odd exponent, then squaring the base compensates for halving the remaining exponent. The loop terminates at zero. For example, 2 raised to −3 yields 1/8 in five charged calls including dispatch.

A missing operand or invalid encoding is a data error. Bind it to the originating request or definition path at the adapter boundary. Mathematical nonexistence is a distinct undefined state. A guarded branch must not evaluate a division on the unselected path. Unavailable capabilities and resource bounds must retain their reason without a result. For example, subtracting 2^4095/3 from itself exceeds the specified cross-product limit even though the true difference is zero.

The [development tests](../tests/test_exact.py) compare all pairs of 31 small fractions with host rational arithmetic, plus power, range, input and budget controls. These checks share a rational representation with the implementation. Independent recomputation, cross-reader parity, workload calibration and scientific qualification remain separate gates.
