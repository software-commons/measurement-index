# Source use in the first edition

**Distribution remains pending.** The [development rehearsal](domain-verification.md)
revealed wording that the inventory alone did not detect. This record
applies to the local projection from e8aace3798447a427fdc6b93441f446b3659667f.
Its distribution digest is
e24d3d0ca1df83974aa9516e4475d592202d244c94a729e9ea25aa62b048f1e3
and the corresponding materials digest is
66bf0d6f3fc99051c648dab809c9b0608e79dcc56c45f93f1ad42b47a9a87989.
The [wording corrections](wording.md) and credit block postdate that
rehearsal. Use its original recipe
for historical reconstruction. Never replace the historical guide in place.

## Specific conflict

The [source](../../sces/records/source/commons-interpretation-1--2.json)
limits this use to links and paraphrases. Compare the following revision 1
claims with the [pinned contract](https://github.com/software-commons/.github/blob/efaa64cf272f219f03ea78433f0db3d05182d8a3/docs/standards/INTERPRETATION_1.md#L33-L35).

| Claim | Location | Finding |
|---|---|---|
| [authority-gaps](../../sces/records/claim/authority-gaps--1.json) | 33 | All ten words of a sentence in order. Capitalization changes. |
| [guard-refresh](../../sces/records/claim/guard-refresh--1.json) | 35 | All six words of the claim match a clause. Initial capitalization changes. |
| [authority-historical](../../sces/records/claim/authority-historical--1.json) | 35 | One verb differs. Review as a close adaptation. |

An independent reviewer reopened the local pinned policy, verified the
four source revision hashes against three Git blobs and identified the
sentence, clause and close adaptations. The reviewer also flagged
authority-receipt, guard-replay, guard-trace, process-reference and
process-rebind. Review all 31 selected policy claims together. The
interpretation source revisions account for two and 24, action evidence
for three and SCIRS for two. Exclude the two unselected conjunction
claims from that count. Keep their repository use in scope separately.
The reviewer did not inspect the archives or grant approval.

The [policy license](https://github.com/software-commons/.github/blob/efaa64cf272f219f03ea78433f0db3d05182d8a3/LICENSE)
and Engine license Git blobs have SHA-256
cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30.
Compare raw Git bytes before checkout conversion. There is no policy
NOTICE in that tree. Preserve the Engine NOTICE for its separate purpose.
The [guide](candidate-guide.md.in) identifies the policy source and
adaptations. The materials check binds the projected guide and verifies
the bundled license against the pinned Engine. A change to either needs
fresh review. The license match and disclosure cannot override a recorded
restriction or select a project license.

## Inspection scope and limits

The local review worksheet has SHA-256
95dc0f1dc286a8a6df1584a181aaee2cba7adff2818c26fc8e1ed7c60943c3c1.
Reconstruct the source-use table from the [materials](materials.md)
by matching each selected source path to each claim's resolved sources.
Retain the citation locator and relation for each direct edge, both
verification records and the original terms. Require exact input digests.
There were 221 claim/source pairs across 42 revisions and 219 claims.
Of 252 dependency records, 186 provided support, 33 context and 33
premises. The additional indirect source pairs are metrology-chain and
metrology-fitness reaching JCGM 200 through nist-trace-2026.

In the rehearsal there were 709 non-archive members including repeats,
419 distinct byte strings. Case-fold text, split on non-word characters
and underscores, and compare contiguous ten-word windows within each
decoded JSON string value and each other text file. Recursively decode
object and array strings. Compare the selected statement separately
against its cited policy passage even below ten words.

- The ten-word match occurred in selection/claims.json and the embedded
  specification. Both source revisions refer to the same upstream text.
- Five matching windows in the representation discovery log concern a
  bibliographic title and link. The title is a search lead. No theorem
  from that lead is adopted.
- The scan covered the three standards and extracted text of the SI
  Brochure and both Luce and Narens publications. pypdf 7.4.2 warned of
  incomplete font support. The Hyndman and Fan PDF matched the recorded
  digest but yielded no usable text. Require visual review. Remaining
  sources without compared text are unassessed by this screen.
- Neither absence of matches nor attribution establishes permission.
  Search logs include unselected works. Inspect formulas, short wording,
  adapted examples, diagrams, embedded text and citations separately.

## Required decisions by channel

| Channel | Scope before approval |
|---|---|
| Source tree, history and retained review inputs | Include claim records and [claim-links.psv](../claim-links.psv), historical decisions, inspection logs, source attachments and derived files. Apply custody limits separately. |
| Inspection kits and earlier projections | Preserve exact historical bytes and withheld status. Carry any later credits separately with the matching hashes. |
| Event kit and stable distribution | Inspect the selection, embedded evidence and use descriptions, guide, reading tree, Engine credits and license. Preserve event identity separately. Check each detached extract with its credits before any separate transfer. |
| Public release, receipts and mirrors | Require the authorized index terms, exclusions, exact artifact digests, source-specific decisions and recipient conditions for each channel. No implied authorization from hosting or a successful check. |

The authorized treatment is independent paraphrase without a policy
exception. Verify the successor bindings before activation. Record
who can decide, applicable grant, versions, uses and exceptions. If reuse
basis, statement or support changes, append the necessary revisions,
repeat independent scientific and rights review, update all affected
bindings and rebuild before advance review. Keep all earlier records
intact. Repeat the scrutiny on the exact selected output. Never use this
development screen as release clearance.
