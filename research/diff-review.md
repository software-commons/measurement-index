# Bounded review of synthetic release comparisons

Reviewed measurement-index revision 8c332a13340a9efc27baca7540bc35457d4446f7 against research/diff-oracle.md, research/diff-oracle.psv and docs/release-diff.md. All eight cases matched.

Using the example constructors independently of the control builder, I checked the expected ordered packages, caller mandates, namespaces, canonical ZIP member contents, attachment hashes and trusted document hashes on each side. For R1 through R3 I reconstructed the full expected reports from decoded members, including both root identities, schema and rule hashes, absent approvals, ordered groups, before and after occurrences and all four record fingerprint components. All reports declared inspection-only admission and unassessed compatibility.

- R1 preserved the formulas root and had empty inventories of changes.
- R2 changed the units package and SYSTEM projection alone. PROGRAM stayed identical and appeared as dependent via the local basis edge.
- R3 changed the units package and SYSTEM evidence alone.
- R4 through R8 returned only errors for the missing foundation, false projected body hash, unsupported profile, wrong owner mandate and edition rewrite respectively. Only R6 returned unsupported.

I repeated request generation and execution and observed equality within this run. The paired pin files capture canonical request and result digests after review. Their SHA-256 values are 99a8faa4b6bbccd9a411b17ce7538aea12d48a8582b7e823ead138b5880b51cd for diff-requests.psv and 9d5f42eec867e73942868e5bb10503204ef70da03fd18bbbc33f81b11d26311f for diff-results.psv. Exact replay also binds archive serialization and error wording beyond the semantic predictions.

This development check shared example constructors and canonical encoding with the implementation. It covered eight synthetic pairs only, without a full suite or campaign. It does not establish cross-platform reproducibility, general graph coverage, authority, compatibility, release qualification or scientific validity.
