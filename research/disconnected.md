# Two disconnected inspection builds

On 2026-12-29 UTC the [driver](disconnected.py) ran two sequential
Linux amd64 containers on one host. The [external manifest](disconnected-inspection.json)
has SHA-256 `abe7a16638ec9ef0a6f4c81a2f5e953e65d819011a99d27045069b2bf99832e9`.
Each pass exported three Git commits again, checked three wheel hashes
and sent only those inputs and the builder program into a fresh container.
The driver compared every returned file as bytes, including both replay
outputs. It compared the input digests and commit identities too.
The transport ZIP and its timestamps have no artifact identity.

The index build tree was `c490c28bddde4b63fdab568da8caccabc2975cd8`.
This differs from the historical source identities embedded in the two
inspection packages. The driver was external to that tree. Git was
2.47.1.windows.2. The image, Python and pip versions, resource limits,
source archives, driver and all nine results are bound in the manifest.

A separate read-only reviewer recomputed all six input digests, checked
the driver and runtime, and compared both nine-file inventories and all
bytes against the manifest. CRC and member uniqueness checks passed for
118 historical, 118 foundation, 168 reader and 178 extended entries.
Five outputs matched workflow pins and two matched prior package records.
The build and environment receipts had no prior standalone pins.
The reviewer inspected the isolation options without observing runtime
enforcement or executing another build.

## Repeat the observation

Use locally retained Git objects for the three indicated commits, the
exact image already available to Docker, and a wheel directory containing
the listed files. Dependency acquisition is separate from execution.
The wheels were selected with pip download using the SCES requirements
at the policy pin and these options.

```sh
--only-binary=:all: --no-deps --platform manylinux2014_x86_64 --python-version 312 --implementation cp --abi cp312
```

In a disposable checkout at the index build commit, copy only the
driver into research/ from this revision and verify its SHA-256.
From that checkout run the following with an absent output directory
and local policy and Engine repositories containing the pinned commits.

```sh
python -I -B research/disconnected.py ../sces ../engine ../wheels ../fresh
```

Compare the entire resulting manifest to the retained one. On a different
HEAD the index input changes. Investigate any difference, including Git
archive metadata, before claiming exact reproduction. The driver requires
six previously known output pins and exact agreement of all nine files.
Compare the retained manifest separately to detect consistent differences
in the other three. The output directory contains first/ and second-clean/
with raw files for independent inspection. Discard incomplete results
if the command fails.

The host stages inputs and compares results. Only the container builds
are disconnected. They have no host mounts, use separate temporary
filesystems and differing paths, disable pulls and networking, and
run unprivileged at half a CPU with 512 MiB memory each. Do not run
concurrently with a competing priority workload. The shared host,
Docker runtime, driver and pinned image remain common dependencies.
This rehearsal provides no independent custody, active publication
selection, science approval or proof for a later candidate. Repeat
the clean builds for the actual candidate with its authorized inputs,
cases, selection report, rights and separately distributed artifacts.
