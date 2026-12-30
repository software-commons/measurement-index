# Review the exact distribution before activation

The [publication controls](../../docs/governance.md) require review of
the actual distribution before activating a selection. A pull request,
merge group and main push can have different commits even with identical
files. Their internal consumer.zip archives contain different event IDs.
Never distribute an internal event archive as the stable product.

## Two identities

For each event keep the [first-edition build](first-edition.md) with S,
C, the tracked blob map, selection, product, manifest and consumer.zip.
The [projection](distribution.py) takes that verified archive. It removes
only the event ID from candidate.json and inventory.json, records the
selected blob map in the inventory, updates its stage, clarifies the
entry guide and rebuilds hashes. It preserves every other member,
including all three SCES files, the source revision, knowledge, routing,
cases, reader, examples and rights notices. No approval travels inside.
The separately retained event.json binds C and both pairs of archive
and manifest digests to S, the blob map and the exact report.

## Order of decisions

1. On an isolated preactivation copy, use the reviewed S and prepare
   the selection once. Preserve the exact three files and evaluation
   instant. Form a detached candidate, perform the full checks and
   independent replay, and build the event archive. Use external paths
   for all outputs. With the reviewed Engine installed run

   ```sh
   python -B -m research.release.distribution "$OUTPUT" "$NEW" rehearsal "$S" "$C" "$TREE" "$REPORT" "$MANIFEST" "$KIT"
   python -I -B -S research/release/companion_check.py "$NEW/distribution.zip" "$DIST" "$CONTENT" "$TREE"
   ```

   TREE is the SHA-256 of the canonical tracked blob map from selected
   verification. The distribution line reports DIST, CONTENT and PROOF
   in order. They cover distribution.zip, its candidate.json and the
   **external** event.json. The rehearsal argument permits construction
   without an earlier pin. It cannot authorize anything.
2. Require independent review and explicit approval of the exact
   distribution for the intended preactivation scope. Preserve the
   bytes, evidence and decision outside the repository. Independently
   establish all governance prerequisites including applicable rights.
   Only then may the authorized custodian bind MI_FIRST_REPORT_SHA256
   and MI_FIRST_DISTRIBUTION_SHA256 to the reviewed REPORT and DIST.
   Preserve evidence of who made each decision and applied the values.
   The variables alone cannot establish this. A different selection,
   even just a changed evaluation instant, requires renewed review.
3. The [event checks](selected-verification.md) rebuild the event
   product and require the reviewed distribution digest. Repeat the
   commands with DIST in place of rehearsal and that event's actual
   C, MANIFEST and KIT. Check the new PROOF against the matching job.
   Never substitute a prior proof. Preserve the original logs. If the
   content differs, stop activation or withhold use and follow the
   applicable withdrawal procedure. Do not change a pin to pass CI.
4. For the actual protected main C follow [retention](retention.md).
   Both disconnected rebuilds must reproduce the distribution and
   proof and match the advance review copy byte for byte. Recheck
   the exact distribution with the isolated checker. Keep external
   authority, build environment, reviewer identity, independent decision,
   traces and check records alongside the event evidence.
5. Complete all required checks on C before sealing. Give independent
   consumers the exact distribution under review custody. Any changed
   candidate requires fresh verification and a new seal and exercises.
   After successful challenges require a separate release decision
   and trusted receipts binding the exact C and distribution. Perform
   the authorized replay on the same bytes. Never edit the embedded
   null approval or reporting fields in place.

## Development check

The [initial review](event-bytes-review.md) identified missing linkage to
the authenticated log and duplicate rebuilds. The retention path now
requires both records and the original review copy for selected events.
The earlier local rehearsal remains distinct.

Projection of the retained local [offline candidate](offline-candidate.md)
gave ZIP SHA-256
252808b20b62eb2ee50b6270d3c3ccf49da62505e1eb6e1b8b4555b2017dd852,
inner manifest
647dbb94546bbd113e369ddbb78941ecf7cbc8877d30b657edec74ac87207020
and event record
f4e678d96695c001366e242de9c0eaf3cc0a6e508f201286fa5cfe40b2eb10ac.
The isolated checker verified the 251 members, reading links and both
examples. This is a local projection with a later verifier. No authorized
selection, approval of content or protected run follows from it.
