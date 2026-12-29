# Linear weight sensitivity

Development composition over [named dot products](linear.md). Call
`measurement.composite.compare(raw, expected_digest, system_bytes, decisions=...)`
with a canonical [request](../schemas/domain/composite.schema.json).
The [synthetic replay](../research/linear_sensitivity_example.py)
shows the required axes, inputs, coefficients, identities and warrants.

Use two panels of coordinate differences on identical named axes.
Specify primary and alternative coefficient matrices with one common
output coordinate. Each cell has output over input units. Do not apply
affine offsets in these products. The four calculations evaluate each
map on each panel with exactly the same axes, vectors, output and
unit system. Matrix row and column order has no significance. Keep
each subrequest digest with the full outer request. Each isolated dot
product uses the linear profile limits and arithmetic budget. Compare
the outputs by exact rational comparison in primary then alternative
order. A positive sign means left is greater. Opposite nonzero signs
mean reversal. Ties remain visible. No ranking preference is implied.

## Review before use

Call with an empty host decision table to recover the required bindings.
Each is the canonical digest of an object with scope equal to the whole
request digest, premise equal to the role and claim equal to its exact
evidence reference. Only the host supplies decisions.

| Role | What to establish independently |
| --- | --- |
| components | Meaning, scale, derivation graph and source reconstruction for each coordinate |
| coverage | Complete inventory, identity, ancestry and alias mapping, and applicability of the disjointness requirement |
| alignment | Coordinate alignment, common reference basis and comparison conditions across panels |
| compensation | Authority for component offsets and any constraints that cannot be traded away |
| dependence | Shared data and other dependence, uncertainty model and limits of interpretation |
| primary, alternative | Authorized coefficients, units, signs, normalization, scientific purpose and limitations of each scenario |

Resolve upstream calculations first. Use a fully qualified immutable
reference for each atomic contribution, including identity in the hashed
content. Record each once per panel across all components, including
zero coefficients. The 4,096 entry limit spans both panels. A repeated
ID even at another revision or a repeated digest flags overlap. One
identity and revision with conflicting digests is malformed. Distinct
IDs cannot prove disjointness. Partial allocations require independent
records and conservation review before entry. A contribution may occur
on both sides if supported by alignment and dependence decisions.
Common evidence, standards and calibration references are separate from
the contributions. A method intentionally counting the same contribution
more than once lies outside this profile.

A supported coverage warrant establishes the underlying contribution
identities and applicable disjointness rule. A detected overlap under
that warrant or an explicit warranted exclusion invalidates the comparison.
Otherwise unsupported premises prevent interpretation. Any outstanding
gap, conflict or unverified condition withholds the result. Only fully
supported inputs return values and signs. Keep the full diagnostics.
A numerical result is conditional. There is no fit, weight search,
statistical inference or general claim of robustness.
