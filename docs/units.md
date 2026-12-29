# Dimension products and affine unit systems

This development contract specifies a conditional calculation on [an immutable unit table](../schemas/domain/unit-system.schema.json). The owner supplies the actual quantity meanings, references, equations, admissible domains, precision and evidence. The adapter must first resolve all imported names and bind the table digest to the applicable method. A unit symbol is display text. It never resolves an identity. No calculation authorizes an inference, validates an instrument or makes two observations comparable.

## Dimension algebra

Represent a dimension by the finite map of base identifier to [nonzero reduced rational](exact.md) exponent. Keys are scoped to their resolved identities, sorted by Unicode code point. Use the empty map when all exponents vanish. For products add exponents, for quotients subtract them, treating absent keys as zero. For an integer power multiply every exponent by that integer. Drop exact zeros after the operation. Each base thus contributes the sum of its input powers when factors are multiplied. This formal rule makes no assertion about which quantities may be multiplied. An exact result with no surviving exponents does not imply that the quantity is a count, angle or interchangeable ratio.

A system may introduce its own bases. Within a system each kind has one dimension vector. Distinct kinds can have identical vectors. The counterexample in [the torque and energy record](../sces/records/claim/si-torque-energy--1.json) motivates checking kinds separately. A basis names the reference convention under which comparison is attempted. Neither matching kind and dimension nor matching symbols removes the need for that reference check.

## Unit graph

Declare each unit with kind, basis, dimension and origin. Absolute means the unit uses a designated common zero. Shifted means no such guarantee. Positive affine edges only, with an exact factor and offset, express a level in target coordinates as y = ax + b. Each edge must preserve kind, basis and dimension. Check the entire graph before conversion. A missing unit is an invalid local binding. A declared but disconnected compatible unit leaves a missing conversion premise. Other transformations require their own reviewed semantics.

1. Traverse components in ascending unit identifier order, considering absolute units first. Traverse adjacency lists in input edge order, storing both the given map and its inverse (1/a, −b/a).
2. Assign the root (1, 0) and breadth-first compose from the root. Following (a, b) by (c, d) gives (ca, cb + d) by substitution. Every visit to a known vertex must give exactly the recorded coefficients. Every absolute unit must have zero displacement from its absolute root.
3. All traversed edges must therefore reproduce the assigned map from the root. By induction, every path from that root reproduces its endpoint's map. Invertibility gives the corresponding result between any pair in the component. Disagreement invalidates the table, even when the request would not use that edge.
4. Invert the root-to-source map, then compose with the root-to-target map. For identical source and target use the identity. Compute a level by multiplying then adding the offset. For a difference between two levels the offset cancels, leaving the factor alone. Retain source and target paths as zero-based input edge indices from their shared root. Preserve the input, system digest, role, applied coefficients and exact result.
5. For an integer power of absolute units, raise the **entire** conversion factor to the exponent. Retain the base factor and resulting dimension separately. Shifted levels cannot enter this operation. The kernel does not parse unit symbols or establish which prefix combinations are legal.

The [level](../sces/records/claim/si-celsius-level--1.json) and [difference](../sces/records/claim/si-celsius-difference--1.json) claims provide an example. Under the rule for temperature coordinates, 273.15 K corresponds to 0 °C. An interval of 273.15 K retains its numerical value in degrees Celsius. A rule that shifts both gives a false zero interval. The [prefix example](../sces/records/claim/si-prefix-power--1.json) distinguishes cubic centimetres from multiplying cubic metres by one hundredth.

## Execution limits and diagnostics

Bound each dimension vector to 64 axes, each identifier to 1024 UTF-8 bytes, each table to 4096 units and 65536 directed input edges. Apply the exact scalar limits to each ordered calculation including inverses and consistency checks. Compile the graph once and charge its validation separately. Pass the same arithmetic budget to all conversions within a request. The result has conditional authority only.

Reject contradictory dimensions within a kind, nonpositive factors, displaced absolute zeros and inconsistent paths. Return incompatible when kind, dimension or basis differs. Return insufficient evidence when the matching units lack a path. The outer reader handles unsupported transformations and budgets separately. Review the [boundary tests](../tests/test_units.py) before relying on any deployment. No graph proves that an owner supplied a scientifically correct relationship.
