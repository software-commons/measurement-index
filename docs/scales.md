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

## Testing a conclusion

The [research record](../research/discovery/representation.md) separates
three questions. Which structure does a measurement represent? What changes
of coordinates are admissible? Does a particular conclusion survive them?
For example, two strictly ordered points give the same answer to a less-than
test after a common increasing change. If the original inequality is false,
it remains false. This observation supplies no evidence that the instrument
measured the intended property.

The [development probe](../research/representation_example.py) applies one
admissible affine map to all free coordinates of a scalar predicate. Each
parameter must represent a coordinate on the same scale. Literals are fixed
mathematical constants. Pass a moving reference level as another parameter.
The program must return a Boolean. The caller must justify this interpretation
before applying the probe. It is not a general test of empirical significance.

Read both evaluation traces. A change in truth gives a counterexample
under the declared assumptions. Agreement is limited to those inputs
and that change. An inadmissible map cannot refute the conclusion.
Missing coordinates or a gap on either evaluation prevent an affirmative
finding. For example, shifting a nonzero denominator to zero makes a
quotient undefined. A missing coordinate is retained even when the proposed
map independently fails a scale restriction.

The [test cases](../tests/test_representation.py) include y = 2x for
x = 2 and y = 4. Doubling both coordinates preserves this equality,
while adding one to each destroys it. The translation is a counterexample
under the real interval profile and fails the origin condition under the
ratio profile. No observation selects one of these profiles automatically.

## Finite maps

List every source and target label exactly once. Require a total map on the source and reject undeclared targets. Require a bijection for these representation changes. Repeated observations of one label share one code. A many-to-one collapse would change the distinctions available, even when all retained values stay in the same order. Such a coarsening needs its own measurement definition.

- **Nominal.** Bijection preserves and reflects equality. The order of enumeration has no meaning.
- **Ordinal.** Lists are ascending, with tied observations represented by the same label. The target index of each mapped label must equal its source index. This permits relabeling the ranks without implying numerical spacing.
- **Cyclic.** Lists follow the same declared orientation. Permit a shift of the origin, requiring every index i to map to (i + shift) modulo the list size. This preserves the successor relation including the wrap boundary. No preferred first item, distance or orientation reversal follows.
- **Partial.** Supply generating ordered pairs on each label set. Reject duplicate edges, unknown endpoints and directed cycles. Traverse in reverse topological order, assigning each vertex the union of its direct successors and their already computed successor sets. By induction on that order these sets contain every and only reachable successor. Align target labels with the source by the proposed map and require equal successor sets. Checking only forward preservation would permit spurious ordering between incomparable elements.

After validation `lookup` returns the mapped label for a known source key. No default label exists. The finite profile allows up to 4096 labels per list and 65536 generating pairs per order. The affine finite set allows up to 65536 distinct positive values. Labels use the [expression token limit](expressions.md). Malformed declarations are data errors. Unimplemented families and reader limits are unsupported. A well-formed proposed change that violates a tested property returns an adverse result with reasons, without classifying its subject.

## Scope of implementation

No data selects executable functions. Logarithmic levels, arbitrary recoding functions, instrument equating, measurement invariance between populations and distributional conclusions require additional evidence and capabilities. The [development tests](../tests/test_scales.py) cover finite permutations, strict orders, bounds and the positive-domain witness. Independent scientific qualification of these operations remains separate.

The [symbolic level comparison](levels.md) handles a restricted logarithmic
case with positive rational inputs and an explicit reference policy.
It uses the order of ratios and does not evaluate logarithms numerically.
