# Distribution inventory and source credits

## Project license

The [Apache License, Version 2.0](../LICENSE) covers Measurement Index’s
original code, scientific definitions and documentation. It does not
relicense third-party content. Preserve the applicable terms, attribution,
notices and restrictions for upstream software, publications, source
evidence and excerpts. Follow the source records for each revision.

The first-edition package carries the project LICENSE at its root.
The Engine’s own license and notice remain under commons_engine.
Keep these distinctions with extracted files. Review each proposed
redistribution separately. Licensing does not establish scientific
qualification or approve a release. See the
[organization’s index policy](https://github.com/software-commons/.github/blob/6f4a00c43d0fa31469294469ce9df0bf785f534f/docs/INDEX_POLICY.md)
and the [materials checks](../research/release/materials.md).

The [first-edition review](../research/release/source-use.md) identifies
policy wording retained in historical claims and the research ledger.
The [wording corrections](../research/release/wording.md) preserve earlier
records and introduce separately verified revisions. Preserve source
credits and verify the actual selection before distribution. The counts
below describe earlier inspection packages.

## Archive boundaries

The [inspection scope](inspection-scope.md) maps each record to its
review status and identifies the reader paths for operations and references.

The [disconnected rebuild record](../research/disconnected.md) binds
the inspection archives and both offline reader runs to exact inputs.

| Object | ZIP members | Contents |
|---|---:|---|
| Third inspection package | 118 | Common document, profile and 116 records |
| Historical reader | 168 | Measurement software and guides, Commons Engine with its license and notice, synthetic example |
| Extended reader | 178 | Historical library plus reference adapters, guides and examples, retaining the same Engine files |
| Nested example in each reader | 3 | Synthetic owner and evidence for inspection only |

Each enclosing count includes the nested ZIP once. Both nested archives
have SHA-256 `a949f8b0cce79bbb5d8a42c5732f2a86a8b51ac7725aac0ef68a299fa3fbbea6`.
The [separate owner rehearsal](downstream-publisher.md) creates a
different temporary archive outside this inventory.

The specification embeds 728 registry records as text, including 41
source revisions representing 40 identities. The two revisions of
commons-interpretation-1 remain distinct. It also embeds 50 guides,
47 schemas, one comparison guide and eight method texts. The reviewed
record grammar is generated from the pinned base grammar. Its logical
path does not name a standalone checkout file. The embedded text table
covers these 834 named texts. Member digests also bind the enclosing
records and their other fields.

The [source registry](../sces/records/source) has 50 revisions of 49
identities. Check the publisher, edition, locator, role, scope, reuse
and preservation information on each record. A source record describes
a publication. Its presence cannot establish that the original is included.
Of 104 repository artifacts, the specification references 99. Eight are
embedded methods. The remaining 91 identify 82 inspection logs, eight
reproduction records and one PDF. Five historical artifacts remain
outside that set.

## Credits and handling

- **Commons Engine.** Each reader contains seven modules and verbatim
  [LICENSE](https://github.com/software-commons/commons-engine/blob/a86b40ced8a6c064b47033a14bcfcbd16f16a35f/LICENSE)
  and [NOTICE](https://github.com/software-commons/commons-engine/blob/a86b40ced8a6c064b47033a14bcfcbd16f16a35f/NOTICE)
  under commons_engine/. Preserve both files with that component.
  The notice credits the adaptation of generic algorithms from
  Software Commons License Index at
  `3c6b6f3dabee56d0333a47b8e7c81a08fcd6d2cd` under Apache 2.0.
- **Bureau International des Poids et Mesures.** [The International
  System of Units (SI)](https://doi.org/10.59161/AUEZ1291), ninth edition,
  version 4.01, June 2026. The [source record](../sces/records/source/bipm-si-9-401--1.json)
  identifies [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
  on PDF page 114. The [preserved copy](../sces/artifacts/sources/si-9-401.pdf)
  is unmodified. Retain the source, credit, license link and change
  statement with any copy. The three development ZIPs omit the PDF.
- **World Wide Web Consortium.** [PROV-DM: The PROV Data Model](https://www.w3.org/TR/2013/REC-prov-dm-20130430/),
  W3C Recommendation, 30 April 2013. Link and paraphrase with attribution
  under the [recorded restriction](../sces/records/source/w3c-prov-dm-2013--1.json).
- **Other cited works.** Use links, citations and bounded paraphrases
  within each record's stated limits. No other original source file
  is included in the registry artifact set. Do not package additional
  originals on the strength of public accessibility or source metadata.
  The four organization-policy source entries also limit this use to
  links and paraphrases.

## Reproduction and limits

Use the pinned [repository inputs](../research/scientific-premises.md),
[historical reader](../research/consumer-kit.md) and
[extended reader](../research/extended-kit.md). Run in a byte-preserving
shell at the repository root.

```sh
python -B -m research.distribution_inventory ../engine ../third.zip ../reader.zip ../extended.zip ../premises.json > ../distribution.json
```

Require SHA-256
`6dd2a5ce48fd5440759afcab6dad660febdc755731967f7b62c7ce5772ec263f`.
The [checker](../research/distribution_inventory.py) verifies the
pinned containers and member inventories, nested example, embedded
texts, source file and Engine bytes. The
[independent review](../research/distribution-review.md) records the
input boundaries. File groups describe location and purpose. They
cannot establish authorship or permission for every passage.
Repeat the inventory against the final edition and separately verify
approval, attributions and terms before distribution.
