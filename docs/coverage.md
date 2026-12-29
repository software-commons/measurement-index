# Discovery and research depth

The [current pointer](../registry/coverage/current.json) names the first
[MI-1 snapshot](../registry/coverage/snapshots/985acbb16f2a78351218ae1d9638c12d14b22b4e10b4359b8130b7a0e6f0d9ec.json).
It describes the inspection inputs. The edition cutoff is
2026-12-28T23:36:41Z. Later access and review events retain their actual
times. There is no predecessor, active selection or release authorization.

The [implementation supplement](../registry/coverage/implementation.json)
joins that inspection snapshot to the subsequent [structural review](../research/release/structure-task.md).
The combined development registry has 246 claim revisions, 261 disposition
events and 51 source revisions. The additional claim describes exact
keys in the fourth structural manifest. Its independent reconstruction
found nine differences between initial allocation lists and later scoped
bindings. All nine reconcile to the reviewed specification. An identity
allocation cannot override a later evidence decision.

## Replaying the two populations

Run `python -B -m research.release.registry_epochs POLICY NEW_DIRECTORY`
from the current checkout with the pinned SCES checkout and a fresh
external destination. This validates the complete registry and checks
eligibility of the additional claim before creating a disposable view
for the earlier inspection commands. The current tree retains the new
evidence and both original acquisition traces. Use the disposable tree
only for historical reconstruction. Its 1,441 registry inputs are byte
bound to the original discovery snapshot. No unlisted additions, changed
inputs or missing files are accepted in either population.

Normal unittest discovery includes the eleven original inspection modules
via test_registry_epochs. They run in a child process from their original
paths with the original evidence inventory. CI also compares the rebuilt
structural manifest with the current SCES source artifact. Publication
and live decisions must use the complete current registry.

## Population

The [charter](../research/charter.md) defines the included measurement
foundations, formal specification and seven reference methods.
The [search inventory](../research/search.psv) separates 36 planned
queries across 14 authority strings. Each query has one literal occurrence
bound to a line in the [discovery logs](../research/discovery). The logs
retain individual results, exclusions, duplicates, access limits and
contrary leads. A logged query establishes neither a unique-paper count
nor scientific acceptance. See the [experimental access limit](../research/discovery/experimental.md)
and [process exclusions](../research/discovery/process.md). No discovery
completeness claim follows.

The 116 allocated leads map one-to-one to 116 entities. These include
38 subjects, 70 operations, seven references and the specification.
Each allocation retains its opaque candidate identity, reciprocal
entity link, origin selector, disposition and reason. The other seven
files under candidates are earlier definition revisions for the same
seven references. They contribute no additional leads. Individual
literature hits remain in their search frames. They are not entities.
The inspection record IDs and original allocation IDs remain distinct.

## Depth

| Dimension | Historical | Conditional | Pending |
|---|---:|---:|---:|
| Foundation subjects | 24 | 0 | 1 |
| Linked subjects | 13 | 0 | 0 |
| Independent gap checks | 13 | 0 | 0 |
| Search assessments | 34 | 0 | 2 |
| Operation roots | 0 | 54 | 16 |
| Regular branches | 0 | 324 | 96 |
| References | 0 | 7 | 0 |
| Total | 84 | 385 | 115 |

The specification has no extra ledger row. Conflict conditions travel
with their operations. Historical findings retain the [amendments](../research/amendment-review.md)
and scoped transfer requirements. Conditional investigations are
[restricted assessments](../research/dispositions.md). Pending rows
depend on the independent challenge. No whole obligation is classified
as inapplicable. All rows remain outside an authorized release.
Individual case-level exclusions and limitations remain in their
source records. The [independent review](../research/release/coverage-review.md)
reconstructed counts separately from the snapshot generator.

## Evidence denominators

The evidence registry has 245 claim revisions for 230 identities.
There are 260 disposition records across time. Use the highest disposition
revision for each exact claim revision to count 230 supported and 15
superseded. Eight earlier insufficient entries remain in history.
Allocation links cover 222 distinct claim paths. The inspection
premises use 218. The snapshot lists the 12 supported revisions outside
inspection. Applicability, source currency and independent review still
require checks before any use.

## Verification

Use the [pinned environment](governance.md) and fresh
[scope](inspection-scope.md), [ledger](../research/obligation-review.md)
and [premises](../research/scientific-premises.md) outputs. Run from
the project root.

```sh
python -B -m research.release.coverage_snapshot ../scope.json ../rows.json ../premises.json
```

The read-only verifier checks both [wire shapes](../schemas/domain/coverage.schema.json)
and reconstructs the assessment from the reviewed inputs. Hashes for
file sets use Commons Engine canonical JSON maps of repository-relative
POSIX paths to raw SHA-256 digests. Snapshot and pointer files use sorted
UTF-8 JSON with two-space indentation and a final LF. The snapshot
filename is its raw SHA-256. The verifier derives the expected path
before checking the pointer. It never follows a supplied pointer to an
arbitrary location.

Retain this snapshot unchanged. For a new assessment issue a successor
with the prior digest, reviewed changes to scope and counts, and an
applicable schema and verifier. Verify the prior bytes and ancestry
before moving the current pointer. Never rewrite an old observation
to reflect later findings.
