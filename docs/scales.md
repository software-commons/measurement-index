# Changes of representation

The [scale change contract](../schemas/domain/scale-change.schema.json) describes a single proposed change. The caller supplies its expected canonical digest independently. Use `measurement.scales.affine` for a rational affine map or `recoding` for an exhaustive finite label map. A successful result establishes only the specified mathematical property under the supplied assumptions. The scale, application domain, interpretation, evidence and permission to use a statistical method require separate assessment.

## Affine maps

Write f(x) = ax + b with [exact rational](exact.md) coefficients. A positive slope preserves strict order since f(y) − f(x) = a(y − x). The interval profile tests this family. The ratio profile also fixes the origin, so b must be zero. This preserves x/y when y is nonzero. The absolute profile also fixes the unit, so a must be one. The ordinal check here accepts only the increasing members of the proposed affine family. It does not enumerate all possible increasing functions.

Specify the domain independently of the scale family.

| Domain | Test | Bound on conclusion |
| --- | --- | --- |
| real | Apply the family constraints | No positivity constraint |
| positive-set | Test every member of the declared nonempty finite set, preserving failed input indices | Only that set |
| positive-real | For positive slope require b ≥ 0 | Every strictly positive real input |

For the last test, ax is positive when a and x are positive, so nonnegative b suffices. For negative b, the positive input −b/a gives zero. This is an exact witness even when none of the samples is close to zero. For example, x − 2 maps 3, 4 and 5 to 1, 2 and 3 while mapping 1 to −1. See the [scope correction](../research/discovery/scale.md) for the distinction in a particular scheduling analysis.

Preserving order does not preserve every conclusion. For x = 2 and y = 4, the statement y = 2x fails after adding one to both coordinates. The order and their difference survive. Under rescaling the numerical difference generally changes. The truth of a claim involving a reference value must be tested after transforming that reference consistently.

## Finite maps

List every source and target label exactly once. Require a total map on the source and reject undeclared targets. Require a bijection for these representation changes. Repeated observations of one label share one code. A many-to-one collapse would change the distinctions available, even when all retained values stay in the same order. Such a coarsening needs its own measurement definition.

- **Nominal.** Bijection preserves and reflects equality. The order of enumeration has no meaning.
- **Ordinal.** Lists are ascending, with tied observations represented by the same label. The target index of each mapped label must equal its source index. This permits relabeling the ranks without implying numerical spacing.
- **Cyclic.** Lists follow the same declared orientation. Permit a shift of the origin, requiring every index i to map to (i + shift) modulo the list size. This preserves the successor relation including the wrap boundary. No preferred first item, distance or orientation reversal follows.
- **Partial.** Supply generating ordered pairs on each label set. Reject duplicate edges, unknown endpoints and directed cycles. Traverse in reverse topological order, assigning each vertex the union of its direct successors and their already computed successor sets. By induction on that order these sets contain every and only reachable successor. Align target labels with the source by the proposed map and require equal successor sets. Checking only forward preservation would permit spurious ordering between incomparable elements.

After validation `lookup` returns the mapped label for a known source key. No default label exists. The finite profile allows up to 4096 labels per list and 65536 generating pairs per order. The affine finite set allows up to 65536 distinct positive values. Labels use the [expression token limit](expressions.md). Malformed declarations are data errors. Unimplemented families and reader limits are unsupported. A well-formed proposed change that violates a tested property returns an adverse result with reasons, without classifying its subject.

## Scope of implementation

No data selects executable functions. Logarithmic levels, arbitrary recoding functions, instrument equating, measurement invariance between populations and distributional conclusions require additional evidence and capabilities. The [development tests](../tests/test_scales.py) cover finite permutations, strict orders, bounds and the positive-domain witness. Independent scientific qualification of these operations remains separate.
