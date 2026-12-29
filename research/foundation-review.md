# Offline foundation review

Both builds are pre-seal. Neither selects a knowledge edition, qualifies a
measurement or starts a downstream exercise. The source field identifies
the input snapshot. Use the build revision as well for reproduction.

From the repository root use Commons Engine 1.1.1 and the SCES checkout
specified in the candidate input review. Run
`python -B -m research.foundation ../sces ../mi-candidate-second.zip`
with a new output path. This reconstructs the candidate input manifest
before packaging. Check the ZIP SHA-256 and then the canonical knowledge
SHA-256 independently. The complete manifest digest is
`1bbe1bd43ace400e41e416259bef41c74aaaff497d821ba42520412a539595ad`.

| Edition | ZIP | Knowledge |
| --- | --- | --- |
| 1.0.0-candidate.1 | ecad73c7a3a74093508965265b181c73af5dc779efde73b952245cd14f22e8df | c7b205740c7c38f6da6cef076bbb68a5c90712af5d415b8c5a191d964063b37c |
| 1.0.0-candidate.2 | 45f986294e01b33db1fa7cfb76a4e341aa0ae08cfb940d811ab429dd8ad15f9c | ff886310b7ca1dba48d89ba1dc0756085555a2774f260adbb150ded19d70db3a |

For the first build use commit 071492573e7b8986d9a57bff9f33a94fb7b5df46
and mi-candidate-first.zip. An isolated reconstruction from archived
sources and saved input manifest matched the original bytes. See the
[first independent answers](foundation-oracle.md).

Independent archive review reconstructed 116 records, 510 dependency
links and 742 embedded evidence records. It identified a misleading
success branch on six description-only operations, incomplete conflict
guidance and ambiguity between raw file and canonical definition hashes.
The successor updates the whole product to revision 2 under the new
rule and schema while retaining the registry allocations, source claims
and definition revisions. Only inspection is advertised for domain data.
All 116 bodies in each build passed their embedded Draft 2020-12 schema.

Exercise the seven common operations against separate expected answers.
Also change just one authority on disposable copies to conflicting and
withdrawn for each operation. Require the corresponding evidence trace
and a null value in both cases. These checks do not determine scientific
fitness, protected authorization or final publication eligibility.

The [second independent answers](second-oracle.md) yielded 28 matches
in the policy knowledge checker at efaa64cf272f219f03ea78433f0db3d05182d8a3
with no selection, approval, report or publication. The checker consumed
the canonical knowledge document and cases. ZIP attachment checks and
the 14 altered-authority trials are separate from that result.
