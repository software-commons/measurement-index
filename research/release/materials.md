# Materials in the first-edition distribution

Run the [inventory](materials.py) on the actual [distribution](distribution.md)
before advance review and again on the protected event output. Use the
approved source S with byte-preserving checkout, full Git objects, reviewed
verifier, pinned Engine and an external destination.

```sh
python -B -m research.release.materials "$ZIP" "$DIST" "$ENGINE" "$S" "$REPORT" "$NEW_FILE"
```

Supply independently established distribution and qualification report
SHA-256 values. Require successful event and product validation separately.
Require exactly one materials digest from the verified step log. Independently
reconstruct the inventory on a disconnected build, compare with that digest
and require the same bytes as the advance inventory. Stop on differences.
Keep the command, inputs, log and output under review custody. The inventory
includes recorded terms outside the selection too. Do not append it to the ZIP.

## Rehearsal observation

The [independent check](material-crosscheck.md) covers the offline development
copy with S at 023d239b172d4e75501a1078b4f13e6278dc2f76,
distribution 252808b20b62eb2ee50b6270d3c3ccf49da62505e1eb6e1b8b4555b2017dd852
and report 27e5e582682a34e29966a822303397fb2ea2d19f3346761665472302f7f95444.
Inventory SHA-256 is
cea13194e31295dfafb08995082bdeb8ca59919e7c33f5afa30d2e0a2a95b171.
The verifier postdates S in this exercise. Do not reuse these digests as
evidence for another distribution.

| Location | What to inspect |
| --- | --- |
| Outer ZIP | 251 members. Three selection files, two nested archives, 239 reading files, two Engine credits and five files covering entry instructions, manifests, routes and cases. |
| Foundation | 118 members including 116 bodies. One specification embeds 834 named texts comprising 728 evidence records, 50 guides, 47 schemas, eight methods and a comparison guide. One schema is derived by the reviewed grammar generator. |
| Reader | 171 members. Compare 161 project files against S, nine Engine files against the pinned source list and one generated library manifest against its contents. |
| Reading folder | 225 exact source copies, 12 guides with redirected links and two examples with changed edition and digest bindings. The transformed table identifies original digests. |

Check the [historical credits and handling notes](../../docs/distribution.md)
with their original scope. Retain the Engine license and notice both in
the library and at the top level under commons_engine.

## Resolve a claim

Look up the exact claim path in evidence.claims. Follow each dependency
record to its basis. The sources list follows both premise claims and
declared upstream source relationships. Review role, scope, locator,
revision, reuse statement and limitations for each source and citation.
A context citation cannot establish a supporting premise. The 219 claims
have 252 dependency records. The 438 verification references cover 42
research executions and 42 independent review executions. Execution IDs
are disjoint across phases. They cannot prove independence of judgment.

Of 51 source revisions, 42 are selected, representing 41 identities.
The specification contains 41 source records. The additional structural
source record is in the retained registry. Of 108 artifacts, 103 are
selected. Eight methods are embedded. The reading copy also contains
finite-quantiles-2.md and rank-2.md. Count the former once when counting
distinct artifacts. Neither the preserved SI PDF nor the structural
observation file appears as an intact byte sequence in any inventoried
member. Preserve each separately with its recorded terms.

## Project terms

The project owner authorized Apache-2.0 for Measurement Index’s original
code, scientific definitions and documentation. The [root LICENSE](../../LICENSE)
has SHA-256
`cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30`.
Its text matches the pinned Engine license. Keep the project file and the
Engine’s separate LICENSE and NOTICE. No third-party source restriction
is waived. See the [scope and credits](../../docs/distribution.md).

The first-edition event kit and distribution include 253 members with this
project file. Bind the file to the reviewed source, the checkout and both
archives. Verify the projected guide against its independent digest.
Review the actual use of each upstream work separately. Keep historical
kits with their original checkers and digests.

With no pins and no files, only a development rehearsal is supported.
The selected-event workflow runs the following command against the
unselected predecessor. It must reject missing or different terms.

```sh
python -B -m research.release.project_terms "$SOURCE"
```

The reviewed distribution command repeats the source check even on a
matching archive digest. The source check uses Git bytes. The builder compares the checkout,
includes the same bytes in the event kit and binds them in inventory.json.
The projection preserves the files. The materials check compares them
against the source again. Inspect the terms independently before relying
on a distribution or redistributing any component separately. Matching
digests establish identity only. Use historical verifiers with their
original pins for earlier editions.

## Approval boundary

Check the [wording corrections](wording.md) and
[distribution conditions](source-use.md) before activation.
The current checker binds the projected guide including
its credit block. Use each earlier verifier only for its own rehearsal.

The checker compares complete bytes, identities and recorded restrictions.
It cannot detect every excerpt, adaptation or attribution requirement.
Review each actual use, quotation, guide, formula, example, generated file,
registry record and separately distributed attachment against the applicable
terms and authorized project licensing decision. Preserve exclusions,
exceptions and decisions for each distribution channel. Unknown permissions
withhold distribution. The inventory always has null approval.
