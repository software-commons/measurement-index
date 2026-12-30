# Comparing a retained snapshot

Use [snapshot.py](snapshot.py) from an independently reviewed verifier
outside the tree. This check covers a single already admitted read-only
Linux snapshot. It neither creates a seal nor grants any authority.

## Before recording

1. Complete [retention](retention.md), candidate and distribution checks.
   Independently establish the protected push, S and C, profile, policy,
   event manifest, event kit, distribution, approval scope and environment.
   Require the original event candidate.json, not the similarly named
   projection inside distribution.zip. Authenticate each expected digest
   separately from the volume.
2. Place the detached, byte-preserving C checkout with its private .git
   directory under checkout. Avoid local-clone hard links, alternates and
   shared object stores. Include all metadata, even hidden files. Put
   candidate.json, consumer.zip, distribution.zip, foundation.zip,
   library.zip, routing.json and cases.json under artifacts.
3. Independently reconcile the full contents against the approved release
   inventory. Include every configuration, reader, adapter, schema, profile,
   baseline capability, attachment, proof and other required input, either
   in its verified package or separately with its approved digest. The
   checker binds the seven named files and inventories all other entries.
   An omitted ancillary input cannot be detected by a later equality check.
   Keep private custody materials inaccessible to consumers. Provide only
   the authorized contract and consumer inputs in the separate trial area.
4. Use a single immutable filesystem with no writable aliases or nested
   mounts. Require a read-only mount, no special files, no symbolic links,
   single-link regular files and no executable tracked files. Disallow
   mount changes. Enforce read-only access outside the verifier. Start
   independent access and attempted-write logging before any consumer
   receives access. Keep logs, caches and outputs outside the tree.

## Record and check

Run with the absolute physical root and the three independently verified
SHA-256 values. Store stdout in a new external file with its original bytes.

```sh
python -I -B -S snapshot.py record "$ROOT" "$MANIFEST" "$DIST" "$KIT" > "$NEW_INVENTORY"
sha256sum "$NEW_INVENTORY"
python -I -B -S snapshot.py check "$ROOT" "$MANIFEST" "$DIST" "$KIT" "$INVENTORY_SHA256"
```

The custodian verifies the initial file list, contents and modes independently.
Authenticate the inventory digest, verifier identity, S, C, tree, original
approval evidence, custody and freeze time in the external append-only log.
Record the remote ref directly against the expected commit. Use that same
inventory digest before and after each exercise and the complete series.
Repeat the remote check at both ends. Preserve step times, identities,
stdout, errors, exit status and independent access logs with each receipt.
Never reset the baseline to resolve a discrepancy.

The canonical UTF-8 inventory uses sorted keys, compact JSON and a final LF.
Paths are relative, with a dot for the root. Directory identity includes
path and permission bits, including special bits. File entries add byte
length and SHA-256. The Git blob map checks compatibility with the existing
tracked tree identity. All content, including .git, also receives separate
SHA-256 checks. Reuse the same frozen copy throughout. An independent clone
can have different metadata even with identical committed files.

Comparing snapshots alone cannot establish the absence of transient writes,
remote ref changes, unauthorized access or changes to external trust. It does
not compare timestamps, ownership, ACLs or extended attributes between runs.
Require independent controls for those boundaries. Any attempted mutation,
missing log coverage, changed ref, unexpected entry, differing bytes or
unverified permission invalidates the affected exercise pending review.
Keep the evidence and repeat against a valid seal as required.

## Development check

The earlier disposable source 51f406c60d18f6afc6c37fa46233d7b82c5ef79e
and candidate d2b0bc68bb7c4a3ede22c622186f02b10c9d5ae0 were restored
from retained packs. The input comprised the detached checkout, nine
rebuild outputs and the distribution. Two disconnected non-root workers
read the same read-only volume. Recording and checking agreed on 3,099
entries, including 2,830 tracked files, 26 Git metadata files and ten
artifacts. The tracked map matched the event manifest. Inventory SHA-256
was 7c92cfad53eda2aa5feba844430471b643fddcdab0a7d08cb1c4307c7b12832e.
The development volume was disposable. This was a filesystem check only.
No downstream case, freeze, access-log attestation or approval followed.
