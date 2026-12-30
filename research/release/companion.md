# Offline consumer rehearsal

Use the [combined projection](combined-selection.md) and its trusted
evaluation digest. Preserve that full evaluation and original routing
sidecar independently. From the checkout root run the following commands
in the pinned build environment. Choose unused output paths.

```sh
python -B -m research.release.companion ../combined-four "$PIN" ../companion.zip
python -I -B -S research/release/companion_check.py ../companion.zip
```

Require ZIP SHA-256
`ad4630502a741ff99807c19bd3d68c9dda8df33b27b24a9c37e755f20be3a25d`.
The [entry page](companion-guide.md.in) is a template for the archive
root. Its links resolve within that archive. Verify the digest independently
before extraction. Never derive trust from the inventory itself.

## What moves with the consumer

* The library and data ZIPs retain their original bytes. The stable route
  inventory retains every field except the specific report digest. The
  builder checks that field against the supplied evaluation and pins the
  remainder to the same digest as the reference rehearsal.
* The reading copy keeps every original library guide byte for byte.
  It adds all 102 distinct local targets absent from the library and
  includes the newer publisher guide and host contract. Build supplemental
  files from Git blobs at `fafdb80014878b4d54436ff08b218b4a2f2ca243`.
  The 12 supplemental research pages with further external references
  use links to that commit. The inventory retains their original SHA-256
  values and records the target paths and Git object IDs. The referenced
  research history remains optional for both offline exercises.
* Keep the library's Commons Engine license and notice. The reading
  tree is for inspection. Its source excerpts, methods, tests and claims
  have their original restrictions. No source PDF is distributed here.
  This inventory supplements the [historical distribution review](../../docs/distribution.md).
  Permission to distribute the complete set still requires separate review.

## Verification limits

The [independent review](companion-review.md) covered the ZIP alone.
CI compares two builds, verifies both example scripts against the checkout
and executes the two documented commands in a temporary directory.
The checker requires an unchanged inventory after each exercise.
These checks do not provide independent clean release builds or establish
scientific approval. The examples continue to deny reviewed use. Never
promote the rehearsal evaluation into a protected selection.
