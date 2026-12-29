# Provisional offline distribution inventory

Independent task distribution_review. Check identity of carried members, upstream reuse fields, nested exceptions, source versus citation and missing credit by recursive ZIP inspection, SHA-256 and pinned Git comparisons. Local inputs only through 2026-12-29 UTC. Repeat on any input or policy change. No publication, legal assessment, external verification or new canonical claim. Preserve this note and local tool trace.

Measurement Index 8387ffbaa46cc177d0e6b688093b0bcf706c311c. SCES 1.0 ab26f278422772f2d9e5d4dd016407d14372a710, bundle 14da3f31f697ab828d4a4560f060dbe511861020db54bea7bc531e20ea0855ce. CI pins the revision. Adoption matches the policy manifest digest. INDEX_POLICY at efaa64cf272f219f03ea78433f0db3d05182d8a3 calls for explicit documentation of licensing, upstream terms and redistributable source content.

## Observed archives

Python 3.13.5 zipfile read all members in memory, recursively opening PK payloads. Names were unique in each container. SHA-256 recomputation matched each complete kit.json files map and each complete knowledge.json attachments map, excluding the respective manifest itself.

| File | Direct members | SHA-256 |
| --- | ---: | --- |
| ledger-third.zip | 118 | 815480e1575182a2faea5ac686ca72d2594d56774e7a47d860dddf80f2cf898b |
| inspection-kit-c.zip | 168 | a5ef96efb6f4ffa499ee966a9423f184d91cb971df079143ffc4b7db5997fbd2 |
| extended-a.zip | 178 | 4b70fdd97f0c961a5db3bf30324ecc3cef0cd60bbdf22bfb64250b9f4bb708ec |
| example/owner.zip inside each kit | 3 | a949f8b0cce79bbb5d8a42c5732f2a86a8b51ac7725aac0ef68a299fa3fbbea6 |

Both kits identify the ledger by digest. Neither contains it. Each owner example adds three JSON members, giving 170 and 180 leaves respectively when replacing the inner ZIP. Base contains 60 Python, 52 Markdown, 52 JSON, one PSV, two engine notices including the license and one ZIP. Extended contains 64 Python, 56 Markdown, 53 JSON, two PSV, the two engine texts and one ZIP. Extension replaces README.md, __main__.py and kit.json, retaining original entry points as inspection.md and inspection.py.

All seven Python files and LICENSE and NOTICE under commons_engine/ match the clean engine checkout a86b40ced8a6c064b47033a14bcfcbd16f16a35f byte for byte in both. The latter two match root originals with SHA-256 cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30 and 03786ed343445e650686ca47f53bec1acb34903ff4a317849789f53f9131bba4 respectively. NOTICE preserves the Apache 2.0 License Index adaptation credit for algorithms.py at 3c6b6f3dabee56d0333a47b8e7c81a08fcd6d2cd. No missing engine credit observed. All 161 sources.psv and eight extended-sources.psv input hashes matched local source files. Output inventory must use kit.json because 43 and three Markdown input digests respectively do not occur as output member digests. Sampled agreement and elapsed guides include rewritten links.

## Evidence and source content

Ledger contains knowledge.json, measurement/profile.json and 116 record JSON members. Its source field is e8ccc98af946806019e345fcdf40100d31c72f14. The specification in measurement/records/d4e0cdac9e5d427a89481a5521905b06.json embeds 728 exact SCES record texts matching the reviewed checkout, comprising 218 claims, 218 dispositions, 251 dependencies and 41 source revisions covering 40 IDs. Dependency bases comprise 218 source and 33 claim references. Citation fields contain locator and modality with byte bounds and digest in eight cases. Also embedded are eight method texts, 50 guides, a comparison guide and 47 schemas. Of these schemas 46 match checkout paths and the remaining reviewed-record.schema.json is a generated path described by research/reviewed_bodies.py grammar.

All 436 verification hashes and 99 artifact hashes matched checkout bytes. The latter cover 82 inspection logs, eight reproductions, eight methods and one source PDF. Only methods were found as full embedded artifact texts. No whole raw or JSON-escaped inspection or reproduction file found in ledger. Checkout sces/artifacts contains 85 inspection JSONL, nine method and nine reproduction Markdown files and one source PDF.

Checkout sces/records/source has 50 public-access revisions covering 49 IDs. Both revisions of commons-interpretation-1 appear in the ledger. Nine checkout-only records are ahn-2009, becker-2017, iso-5725-1-2023, iso-process-2017, nist-block, nist-censoring, nist-pair, nist-variance-detection and tal-2017. The reuse fields for 49 checkout revisions and 40 carried revisions specify citation or linking and paraphrase. These include four Apache-repository records, three NIST local-use cautions, jcgm-200-2012 recording no reproduction permission obtained, and w3c-prov-dm-2013 requesting dated attribution. The embedded W3C record identifies publisher, Recommendation date 30 April 2013 and dated URL.

The sole retained source file sces/artifacts/sources/si-9-401.pdf matches bipm-si-9-401 revision 1, 3503078 bytes, SHA-256 1122cf38e25b23d780a30607c68f7350b2b6d1f9970a89947aaa87a45ecbb20a. Local pypdf inspection of PDF page 114 confirms a CC BY 4.0 statement naming author and source credit, license link and change indication. The record identifies BIPM, title, edition 9 version 4.01, DOI, source URL, license link and unmodified status. Ledger carries this metadata and digest only.

## Open limits

No member digest matched the recorded external source hashes, no PDF signature or common PDF base64 marker was found, and no unexpected additional third-party payload was identified. The checks cannot establish originality of every passage, detect arbitrary transformations or independently verify terms of unavailable upstream documents. No source IDs matched literally in either kit. This does not rule out conceptual use.

No tracked index LICENSE or NOTICE or kit-wide index license was identified. Engine texts are scoped to that component. The source reuse fields and artifact hashes alone do not document terms for original index code, documentation, examples or data. Explicit index terms and a component-level account of carried content versus citations remain unresolved against INDEX_POLICY. This is a bounded inventory observation only. No releases, approvals, campaign runs or repository changes.
