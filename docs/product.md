# Offline Measurement products (development)

For an independently installed operation see [offline admission](operation-admission.md).

For the two-record units and formula case see [reviewed quantity use](quantity-access.md).
An unavailable common lookup raises WithheldLookup with the original engine
result. The reviewed adapter retains it and withholds calculation.

[Profile schema](../schemas/domain/product.schema.json) · [Reader](../measurement/product.py) · [Synthetic publishers](../research/product_example.py) · [Conformance examples](../tests/test_product.py)

This version supports structural inspection and feature negotiation. The common view exposes identity, provenance and links. The rich view retains the definition and the evidence map. A consumer still needs a separately installed reader for that definition, an authenticated release decision, applicable scientific reviews and authorization for the actual operation. Never treat an inspection result as a release decision.

## Make a product

1. Choose a dataset, exact edition, source revision, owner and one or more stable namespaces. Allocate opaque lowercase 32-hex local IDs. Keep them through label changes. Within a package, local IDs are unique across namespaces. Map each to the identical common record ID. Issue a new record revision when the definition changes.
2. Write one nonempty object per record in `measurement/records/<id>.json`. Use Commons Engine canonical JSON, including the final LF. Use portable integers between −9007199254740991 and 9007199254740991 inclusive. Encode quantities with the relevant domain grammar. The structural reader preserves unknown data without evaluating it.
3. Write `measurement/profile.json` in the same encoding. Use the exact version and limits from the schema. List namespaces once in Unicode code point order. The foundation sets foundation to null. Every other edition pins the same foundation by owner, dataset, edition and canonical knowledge digest, including products using only its interface. Pin every schema, rule and feature by qualified ID, revision and SHA-256. Use owner-scoped IDs for specialized features. Changing a definition under the same feature ID and revision invalidates the set.
4. For each top-level field in the body, map its exact key to one or more local evidence IDs with their common ledger revision strings. Each must occur in the common record's evidence list. These coarse bindings do not replace field and branch paths, premise lineage, negative evidence or dispositions inside the domain evidence package. A local registry is sufficient for an independent external consumer. It cannot grant Commons approval.
5. List relations in common link order. Each repeats the role (common relation), ID, expected namespace, kind and revision. A local link uses null external. An import adds the external owner to the common dataset, edition and digest. Mark every prerequisite as a dependency. An association alone cannot justify a calculation. Any specialized reader must verify the declared roles and their completeness against the body, including any local or imported formulas. The inspector cannot infer that semantics from arbitrary JSON.
6. Project one row per record into a software-commons/1.0 knowledge document. Use schema ID `measurement/product/1` and independently version the common schema and rules. Provide a `lookup` operation of kind `get`. The exact fact inventory is namespace and kind as strings, revision as an integer and body_sha256 as a string computed from the original attachment bytes. Preserve aliases, evidence and links. Declare the loss as `identity-only`. No measured values, equivalence or authorization can be inferred from that projection.
7. Bind every attachment by its SHA-256 in the common manifest. Build the ZIP with Commons Engine package_bytes. Distribute the expected knowledge digest and owner mandate through an authenticated channel independent of the archive. For publication also pin the exact distribution bytes. The reader checks the canonical common document digest and the actual attachment bytes. It does not attest ZIP byte identity or publisher identity by itself.

## Inspect locally

Call measurement.product.inspect with a list of Input values, the exact entry ID in the last package and one operation name. The caller controls local ZIP paths, trusted knowledge digests, owner and exact namespace tuples, plus optional Commons Engine approval objects. Load the foundation first, import targets before their users and the requested owner last. Supply only the complete package closure. A standalone foundation needs one input. Never obtain a path or approval from publisher data. Recheck authority and expiration at the point of use. The output is a snapshot.

All record, attachment and relationship inventories must match. No extra ZIP members or duplicate dataset editions. Strict ordering prevents reverse imports. Local association cycles are allowed. Dependency cycles are invalid even outside the selected path. Enforce 4096 records and 4096 links across the input set, at most 32 dependency levels counting both ends, and JSON attachment depth 32 counting the root and leaves. Engine package limits also apply. Missing mandatory packages, wrong digests, aliases used as identities and contradictory qualifiers fail structural inspection. Exceeding supported limits or encountering a different profile raises UnsupportedOperation, a subclass of DataError. Handle it first.

The report includes package identities in input order and records in dependency order. Each record retains its body, profile entry and complete Engine lookup with evidence, qualification status and trace. The derivation closure uses the same named operation on each contributing record. For that operation the publisher separates necessary meanings, optional nonsemantic metadata and computational requirements. The host passes semantics and computations as separate collections of lowercase SHA-256 digests of canonical feature reference objects, including their ID and revision. Schema and rule references are always necessary meanings. Unknown optional metadata stays available.

| Capability | Meaning |
| --- | --- |
| unsupported-interpretation | At least one operation declaration, schema, rule or mandatory meaning is unavailable |
| unsupported-computation | Required meanings are present but a declared computational capability is missing |
| features-present | The supplied inventories cover the declarations. No algorithm has run and no scientific claim has been accepted |

An empty computation list adds no execution capability. The caller must check what the operation actually promises. A dishonest declaration, missing type check, unresolved scientific premise or withdrawn authorization can still prevent use. Keep the Engine status, operation capability and scientific decision separate.

## Worked check

See [comparing two pinned releases](release-diff.md) for change inventories and downstream review impact.

The synthetic unit publisher supplies a unit system. A different owner publishes a two-axis formula pinned to those unit bytes. The test reopens both packages and passes the resolved definitions to the existing quantity reader for the coordinates 8 and 2 on ranges 0 to 10. Equal weights yield 1/2. Another publisher can repeat this without changing the first ZIP. No preference or validity follows from the calculation. The example's claim IDs and feature pins are synthetic, and the evidence is provisional. This test cannot count as an independent post-freeze exercise.

Run `python -B -m unittest discover -s tests -p test_product.py` with the pinned Commons Engine available. Run `python -B -m research.check_examples` with the repository schema dependencies to check both example manifests.
