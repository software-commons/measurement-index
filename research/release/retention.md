# Retain an existing first selection

Use this procedure on a disposable detached copy **before sealing**.
The [rehearsal procedure](offline-candidate.md) creates a new commit.
This path accepts only an existing C. It never prepares a selection,
changes an evaluation time, activates a dataset or grants authority.

## Independent custody

After admission, follow the [snapshot inventory procedure](snapshot.md)
for the original read-only tree and the external audit requirements.

Address the [initial review](retention-review.md) before relying on an event.

1. Obtain authenticated metadata for the final main push in
   software-commons/measurement-index. Independently check event type,
   target, before S, after C, workflow and action bytes, branch protections,
   run IDs and attempts, required job results and absence of bypass. Retain
   the original metadata, check decisions and raw logs for **both** SCES
   and Measurement on C. A PR, merge group or different push cannot substitute.
2. Take the original UTF-8 Measurement verification step log for that attempt.
   Require one final verified selected line with S, C, report, manifest,
   kit and traces in that order. Check the report against the independently
   established digest from before submission. Require completed successful
   jobs even if this line exists. The tool checks the marker and bytes.
   Only the custodian can establish their origin and the event's authority.
3. Outside the repository, record source, candidate, report, manifest,
   kit and traces as lowercase hex strings. For a selected event require
   exactly one [distribution line](distribution.md) in the same step log.
   Add distribution, distribution_manifest and proof from that line in
   order. Check the distribution against the retained advance decision.
   Omit those three extra keys only for local-rehearsal. Add log with
   the SHA-256 of the original step log and run with the value
   `software-commons/measurement-index/actions/runs/<id>/attempts/<attempt>`.
   Serialize a flat JSON object in sorted key order with no spaces and one
   final LF. Authenticate the handoff SHA-256 separately. The special run
   value `local-rehearsal` permits an earlier local build log for development
   only. Reject it unconditionally for release, regardless of byte equality.
4. Retain immutable copies of the exact reviewed verifier source, interpreter,
   host and Git environment, dependency receipts and pinned container image
   under appropriate rights. The retained folder holds both Git packs,
   dependencies, build worker, handoff, step log, selection files and
   comparison archive. Preserve the other custody materials separately.

## Commands

Use trusted tools, a byte-preserving detached C without remotes, the
[offline inputs](offline-candidate.md), and the [combined projection](combined-selection.md)
folder containing the historical foundation.zip. Use fresh external sibling
destinations outside **all** repositories and input trees. The CLI disables
optional Git index writes. Independently compare original inventories and
bytes before and after. Run with the pinned Engine available.

```sh
python -B -m research.release.retain_event retain "$COPY" "$HANDOFF" "$HANDOFF_SHA" "$LOG" "$SCES" "$SCIRS" "$ENGINE" "$WHEELS" "$DEB" "$REFERENCE" "$SAVED"
python -B -m research.release.retain_event replay "$SAVED" "$SAVED_SHA" "$HANDOFF_SHA" "$OUTPUT" "$ADVANCE_COPY"
```

ADVANCE_COPY is the independently held distribution.zip reviewed before
activation. Omit the last argument only for local-rehearsal. For selected
events require both first-distribution and second-distribution directories
to contain identical copies of distribution.zip and event.json. Check
their hashes in comparison.json and against the authenticated handoff.
Trust SAVED_SHA only after checking the retained inventory, handoff and
candidate against the custodian's records. Preserve the printed retained
and compared digests independently. The historical reference is fixed
by the reviewed verifier. Preserve every generated file. The two workers
rebuild separately and compare all nine output files. Each kit, manifest
and retained selection must agree with the external pins. Replay the common
traces on the equal product and require the recorded digest. Require exit
zero and the final comparison.json with the expected run, handoff, retained,
traces and reproduction digests and null approval. Partial folders or a
reproduction.json alone confer no successful comparison. Preserve failed
attempts separately and use a fresh destination for any retry.

The isolated record checks, domain operations, independent consumer review,
independent rebuild by a separate verifier, release authorization and sealed
challenges remain distinct obligations. No protected selection has been
performed by this development exercise.

## Development observation

The existing [offline rehearsal](offline-candidate.md) supplied a detached
copy of C at bc2ff1953ca9009f0e4de8c8f156329b9780303c. The local handoff
SHA-256 was 6f294d98be8be3dfb0319ee71724a69db40b6b636595125aafb94824da049c51.
The initial retention digest was
bb993ebb5d9cc049178a7d547034ef9298f8507e3c65f16e1fa04b1c0a8606fe.
Two disconnected workers produced nine matching pairs, reproduction digest
1155c0c56ab5478bf9cf99307e3996ff6059e91b7f1065ed663043fbae692659
and comparison digest
ace9ef017922de58680e2e1db3ae5d8a837f4e1f12424ef5988a9dec8ae8a7f8.

After the static review, the CLI rejects nested output, disables optional
Git locks and retains the pinned comparison archive. Retention digest
bd1a0d1181e7fe6dbb895849f76243c0d1e666ed69dc4e516e177bd8ab5035e3
differs only in the retention script identity within the record. I compared
all retained input and selection bytes and both reconstructed worker input
maps with the earlier run. I substituted the saved, hash-checked worker
outputs at the invocation boundary and repeated the comparison with the
newly retained archive. The trace digest again matched
0c9790697e641eef916b689a567873925551e22b7bf4abaaec06f84dbb72b029.
This last check used saved results. Require two fresh executions and
independent verification of any actual selected event.
