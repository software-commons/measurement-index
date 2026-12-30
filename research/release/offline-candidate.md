# Rebuild one retained first-edition candidate twice

This is a disconnected development check of the [first-edition recipe](first-edition.md).
It does not activate an index. Source S was merged commit
`023d239b172d4e75501a1078b4f13e6278dc2f76`. A network-disabled container
made a detached C at `bc2ff1953ca9009f0e4de8c8f156329b9780303c`. The
[driver](offline_candidate.py) and [worker](offline_worker.py) were
external to S during this run. Their identities travel with the retained
inputs. The candidate pack and all operational data remain outside the
repository. No selection is taken from a running application.

## Environment

Use the [inspection build](../disconnected.md) image, three wheels and
two policy revisions from the first-edition workflow, plus the pinned
Engine. The image lacks Git. During a separate acquisition, a disposable
project container used Debian's trixie main archive at
[deb.debian.org](https://deb.debian.org/debian/) with the Debian archive
keyring supplied in the image and APT index verification. Retain the
amd64 git package version 1:2.47.3-0+deb13u1 with SHA-256
`3e35662fd5c46add561703e54031a1d8ad9df45811927689f0a51122b13be722`.
The builds use only the verified local copy. No dependency is installed
on the host or in a shared image. Git runs from a private 96 MiB
temporary tool directory. CPython 3.12.16 loads the Engine from its
exact checkout and the three wheel dependencies from a temporary
environment. Git 2.47.3, pip 25.0.1, C.UTF-8, UTC and hash seed zero
were recorded.

Run only with available project capacity. Use one worker at a time.
All three workers use no host mounts, no pulls, no network, a read-only
root filesystem, private temporary storage, UID 65534, no capabilities,
32 processes at most, half a CPU and 512 MiB memory. The host prepares
and retains inputs and compares returned bytes. The two build workers
share a host, driver and image. They run in different fresh directories
with no shared temporary files.

## Retention and repeat procedure

Use new external output directories. Supply verified local repositories,
wheels and package with the recorded identities. Run from the project root.
The prepare action is only for a new **disposable** selection. It takes the
full source commit, SCES repository, interpretation policy repository,
Engine, wheel directory, Git package and retention destination in order.

```sh
python -B -m research.release.offline_candidate prepare "$S" "$SCES" "$POLICY" "$ENGINE" "$WHEELS" "$DEB" "$RETAINED"
python -B -m research.release.offline_candidate rebuild "$RETAINED" "$RETENTION_PIN" "$NEW_OUTPUT"
```

For identical reproduction run only rebuild. Authenticate retained.json
independently. Preserve it with the inputs and selection directories.
The pack files contain Git objects for the exact base histories and the
selected delta. Preserve the original files, including the original pack
encoding. Never trust a pack received solely from an unverified candidate.
Preparing again changes the selection timestamp and candidate identity.
The output includes first, second and reproduction.json. Check exit status
and the independently held report digest. Incomplete output has no standing.

Each worker reconstructs S and the selected checkout, regenerates the
inspection ancestor, runs the SCES validator against S and checks the
exact three additions on C. It runs the non-fixture interpretation checker,
builds the unapproved consumer kit and executes both examples in isolation.
The outer driver requires identical bytes across all nine returned files.
ZIP transport timestamps between the host and container carry no identity.

## Recorded result

The [reproduction manifest](offline-observation.json) binds all retained
input and output digests. For this run the retained and reproduction
SHA-256 values were respectively
`6fd8fdf22416f08442b56761507526ff5995fb821119b5b3c1513140224b0684`
and `768204e73421a94150cd5ffdf395ed653d2033077172e5708093ab2be888f204`.
Both SCES checks in preparation selected 219 claims. Both clean builds
validated that same selection. All nine outputs matched, including
the example logs and environment record. Keep the [independent check](offline-review.md)
with this record.

The retained candidate was local. Its artifacts cannot stand in for
protected review, rights clearance, independent custody or a later
candidate. Do not issue a release or start sealed trials from this run.
