# Source and selection for the first edition

Use [the adopted policies](../../docs/governance.md), the reviewed build
environment and separate clean local Git repositories. This procedure
prepares unapproved artifacts. [First selection checks](selected-verification.md)
require the unselected predecessor, external report pin and
[advance distribution review](distribution.md).
No workflow here publishes, issues a receipt or seals a release.

For the six offline consumer examples and cross-edition replay, follow
[the handoff procedure](role-handoff.md).

## Inputs and custody

Start with a trusted full Git commit S that contains the recipe, all
source and evidence inputs, an unselected registry, scope decisions and
the required distribution and build arrangements. Verify protection,
independent review and environment pins separately. A Git object name
identifies contents. It cannot attest permission or completeness.
Supply an independently verified SCES checkout, interpretation policy,
Commons Engine and a rebuilt [inspection input](../scoped-package.md)
outside the worktree. Install only reviewed dependencies. Use clean
detached checkouts with no remotes, replacement objects, untracked or
ignored files, bytecode or line-ending conversions. Never run this
on a working branch. The code and policies must be trusted before use.

At S, reconstruct the earlier registry and original test layout before
building the inspection input. Supply absolute paths for the policy,
new external view and both new ZIPs. Keep the generated files outside
the view and source checkout.

```sh
python -B -m research.release.registry_epochs "$SCES" "$VIEW"
(cd "$VIEW" && python -B -m research.scoped_package "$SCES" "$INSPECTION" "$PREVIOUS")
```

The [builder](first_edition.py) checks the tracked paths against Git
blobs, including the recipe. It uses the [same scope checks](combined-selection.md)
for 218 precisely referenced scientific claims and one later structural
claim. The two cutoffs remain separate. No other claim becomes eligible
through registration alone. Keep [the reuse limits](transfer.md) and
the policy on discretionary decisions. If this exact selection is no
longer supportable, stop and obtain a revised review before rebuilding.

## Prepare outside the canonical checkout

From a disposable checkout at S with an independently supplied full
commit ID, use absolute paths to the prerequisites.

```sh
python -B -m research.release.first_edition prepare "$S" "$SCES" "$INSPECTION"
```

The driver checks eligibility, writes the selection, invokes the pinned
SCES validator with --write-build and repeats validation against S.
Require exit zero and retain the final prepared line with the tracked
blob map digest and report digest. Preserve the whole original report.
Do not trust a digest read back from untrusted candidate files.
Each prepare records a fresh evaluation time. For reproduction retain
C and the trusted digest and run build again. Never recreate the selection
to stand in for an earlier evaluation.

A later candidate C must descend from S. Its final tree adds only
sces/publication.json and claims.json and qualification.json under
sces/releases/measurement-index-v1/. No other changed or removed input
is permitted. Candidate custody must independently verify S, C, the
trusted base and the exact report digest. A changed merge identity
requires a new candidate review. This is a first-edition procedure.
It rejects reusing a previously selected source.

## Verify the candidate

In a separate clean detached checkout of C with S in its history run

```sh
python -B -m research.release.first_edition build "$S" "$C" "$PIN" "$SCES" "$ENGINE" "$POLICY" "$INSPECTION" "$OUTPUT"
```

Use a fresh external output directory. Require exit zero, a consumer
line with the consumer.zip digest and a final built line with the
candidate.json digest. Preserve that manifest
with the exact inputs. It binds both commits, the candidate blob map,
the three selection files, the foundation, library, cases, routing
and knowledge identity. Retain the acquisition and environment records
separately. Discard incomplete output from consideration.

## Consumer kit

The builder assembles consumer.zip twice and compares every byte.
Keep both external digests under independent custody with the exact
commits and report identity. The kit contains candidate.json, all four
product files, the three original selection files under selection/,
reading material from S and the Engine license and notice. The outer
inventory binds the candidate manifest. The manifest does not contain
the enclosing archive's digest. Authenticate the latter separately.
No approval or release receipt is included.

Use the verified checker from the reviewed source, with the external
archive and manifest pins in that order.

```sh
python -I -B -S research/release/companion_check.py "$OUTPUT/consumer.zip" "$KIT_PIN" "$MANIFEST_PIN"
```

The checker reopens the candidate and report, checks local links and
hashes, reverses the three substitutions in each example and verifies
the resulting program against a fixed original digest. It runs the
two examples in isolation and checks for changes to the unpacked files.
The two printed example hashes cover raw stdout in command order.
Preserve the original [historical rehearsal](companion.md) independently.
Example authoring predates this candidate and cannot serve as a sealed
independent challenge.

The production path revalidates SCES against S, checks exact selected
claim texts, dependencies and input hashes, then runs the adopted
interpretation checker without a fixture flag. It checks withdrawal,
an incorrect report digest and unapproved reference access. Revision
four retains its reviewed structure. Original body states identify the
investigation stage. The first-edition product still requires independent
authorization for use.

## What CI establishes

The separate [disconnected build record](offline-candidate.md) covers
two fresh workers and a retained local selection. It preserves one
evaluation time across both builds.

Development runs exercise this path on a local throwaway commit in
a detached repository without remotes. They check the library and cases
against the historical rehearsal. Their source is the workflow checkout.
Neither that checkout nor its ephemeral child constitutes an authorized
freeze. An actual candidate still needs protected checks on the exact
reviewed commit, full disconnected builds, independent consumer kit
verification, operational review, rights clearance, custody and all sealed
challenges. Never transfer a CI rehearsal digest to a release.
The [independent development review](edition-review.md) identified the
historical layout prerequisite now included above. It covered source
inspection only.
