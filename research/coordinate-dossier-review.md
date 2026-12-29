# Named coordinate and specialist review record

The [investigation](discovery/coordinates-pass.md) concerns the four
[models](../sces/artifacts/methods/coordinates-1.md) frozen at
`9319171ebb4fbbf322f2219ded83b3202791656e`. Procedure terminology
comes from [JCGM 200:2012 English 2.6 and Note 1](https://www.bipm.org/documents/20126/2071204/JCGM_200_2012.pdf#page=34).
Its wording cannot prove the deductions. Read each derivation under
its stated assumptions and preserve the separate source judgments.

## Rejected review and replacement

The first review started at 13:47:46 UTC on 2026-12-29, before research
completed at 13:49:20. SCES rejected the overlap at coordinates-contraction
with review-independence. The whole overlapping run was excluded before
publication. No timestamps were changed. The packet preflight now detects
this sequence before paired assembly.

The [fresh independent replay](../sces/artifacts/reproductions/coordinates-sequential-1.md)
records an initial floating-point setup error and the exact rerun.
Repeating the corrected block reproduced all output. Named sums were
5 and 3 while positional sums were 9 and -1. The row result changed
from 4 to 28 with consistent conversion. Of eight sign matrices,
four failed despite nonnegative pair forms. Direct and propagated
covariance agreed for three dependent outputs. The difference of a
repeated input had variance zero. Ignoring both cross terms gave eight.

The replacement review ran from 13:51:17 to 13:54:03 UTC. Research
judged the vocabulary insufficient as mathematical support. Independent
review accepted it as terminology. Both accepted each procedure premise
within scope. See the separate original assessments and trace records.

## Independent mapping checks

The [packet](coordinate-dossiers.md) at
`eec0379b89a73a4ac059b2d1933df6e6879f4186` had SHA-256
`296082c6a58096400649df223676f3974d4347d211c04f1c173b8b1cde6c5c2b`.
The mapping reviewer joined 84 unique cases to four answer sheets,
checked boundaries and recomputed all receipt digests.

- Among 36 numerical cases, exact rational recomputation agreed with
  all 12 conditional outputs and their labels and units. Six cases had
  insufficient information, 12 had data errors and six were unsupported.
- Thirty descriptions left computation unsupported. Six more had malformed
  descriptions. Five adverse cases failed a premise. The logarithm case
  was inapplicable. All six conflicts remained insufficient.
- All 12 historical substitutions visited only the original, reproduced
  the prior response and withheld both changed-scope attempts.
- Across 22 indexed claims the review found 16 model, 23 limit and 414
  host references. Specialist cautions remained limits. Only the two
  successful propagation examples refer to the GUM sensitivity formula
  and the difference-specific VIM caution.

The earlier investigation gate rejected a change to research/packet.py.
Moving the preflight out restored the frozen assembler. Rebuilding at
`d83672f7ec51ec0be931e3de93f3006bc13cdd99` produced 1,506,447 bytes,
SHA-256 `9bef31bdb19a2be42464a24c9ba013d56f61c1e05a2bbd9630f64b8d6de3ed5f`.
After replacing just sources["research/packet.py"] in the first report
with the corresponding second digest and canonically encoding, the
bytes matched. Use the second revision for reproduction.

The mapping review used the embedded claims without a new examination
of external authorities. No independent protected approval or specialist
execution follows. All 72 branch obligations remain open.
