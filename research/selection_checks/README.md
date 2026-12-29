# Active selection differential check

These controls apply to the [detached rehearsal](../selection-rehearsal.md).
They exercise the actual policy and data in an unpublished local edition.
They give no authorization to publish, operate, reuse a decision or
replace any protected check.

Use the original retained selected and withdrawn checkouts, the two
pinned policy checkouts and the project Python environment. The
selection digest below is a **selection file** identity, distinct
from the qualification report and knowledge document digests.
The observation checker pins the original input tree and reader set.
A new rehearsal with a new clock requires new expected identities and
independent verification.

```sh
python -B -m research.selection_parity ../mi-local-selected ../sces \
  b71d3d5cdc4644060b8e86d856e8cd270937633b \
  8adec3e81fa0a04c92ae0eee25d783f5285fa1dc2e10a9b78bc8107000ff1672 ../pairs
python -B -m research.selection_checks.replay ../mi-local-selected ../commons-policy ../pairs ../replay
python -B -m research.selection_checks.challenges ../mi-local-selected ../mi-local-withdrawn ../sces ../adverse
```

Require a successful process exit at every step. A log can be written
before phase checks finish. The replay runs the pinned oracle in
isolation and retains its stdout, one complete output set and a final
complete.json binding both logs, the checker and replay. Keep both logs,
independent observations, replay outputs and adverse logs outside the
index. The oracle checks the precise original paths and the local
assessment clock. Keep the two policy roots and both index identities
distinct. The active inputs are read from the detached selected tree,
the driver and offline reconstruction code from the development tree.

## Comparison boundary

The default shadow session continues to refuse any active selection.
Opt in with an independently supplied digest. Require an exact file
name and unchanged content. The pin is part of the dependency context.
A mismatched selection drops the baseline. Every full and trial run
rechecks history, releases, advisories, eligibility, coverage and both
SCES builds. Each build records the selected identities and artifact
digests. The policy checks both generated bodies for equality and
compares them byte for byte to the files. The outer guard requires
two equal receipts matching both the observed reads and the tree.
Only schema results and investigation snapshots can be reused.
History batching reads all prescribed bytes.

The independent standard-library oracle checks both complete result
objects, exact call inventories, dependency certificates and edition
conditions. The registry comparison records edition screens. The
subsequent replay explicitly applies the selection edition gate on
each path before reconstructing the prior and current inspection
outputs from its decisions. It then rebuilds the selected projection,
checks its external identity and compares all four sets of bytes,
including active interpretation traces. This is retrospective replay.
Freshness and live qualification still require new protected runs.

The adverse exercise starts a separate checkout with no remote.
It uses the original charter commit as an empty history baseline
solely to isolate three publication checks. A withdrawn pointer must
fail before a rebuild. A modified claims file must fail digest
verification, then removing it must fail release completeness.
No rejection seeds a cache. These are cold rejection tests without
history acceleration. The positive control uses the actual source
base and checks nonempty history. Tests also inject missing selection,
pin changes, stale outputs and success without build receipts.

## Observed on 2026-12-29 UTC

All three commands exited successfully. The [completion record](observation.json)
has SHA-256 `fcc92d69b0e5b1701184c2819c03ca140b5913632589beb3fa69aa629567b0ac`.
The original external directories are mi-selection-parity-1,
mi-selection-replay-1 and mi-selection-negative-2 respectively.
The host ran CPython 3.13.5 with attrs 26.1.0, jsonschema 4.10.3
and pyrsistent 0.20.0. The driver extended ce9f267f496214a64dca20a914ce8e5df9c61202
with shadow.py SHA-256 `0e388f66c65f9e4ec6b2d3d78d4ff064e292deae35e4596c13f4e82e625c875a`
and selection_parity.py `511c070ed3eea9a6c176a5da933e6c79edb165481f3414aceeb67c79b5ff6e6c`.
The independent checker binds the entire top-level research reader map.
The observation records separate checker and replay identities.

| Assessment time UTC | Full seconds | Trial seconds | Reused record paths | Reused snapshots |
|---|---:|---:|---:|---:|
| 20:38:34.322901 | 407.35 | 544.15 | 0 | 0 |
| 20:54:47.627501 | 789.12 | 580.47 | 1,336 | 37 |

Each lane covered 1,440 historical reads, 2,672 record schema calls,
230 eligible revisions and 218 selected claims. All four replays
agreed byte for byte on eleven inspection outputs, the selected archive
and the trace record including 28 common cases. The selection checks
were read-only. The trial took longer cold and less time warm.
The timings exclude outer controls and replay. The full path remains
compulsory and these observations establish no net saving.

| First rejection | External log SHA-256 |
|---|---|
| withdrawn-release | `6ae9963fc946c772ddb048ed3f94b28643e4f9be0797d6eeb80ab3bb29ac88e3` |
| artifact-digest | `4c69f259b8c48628ee0a91ff670bdc635bfd92e68c0042dba7f35dfd883797c1` |
| incomplete-release | `e5ac379c2ac440372650d91142d86d1df89228b2c3b8a309f9ef654311110d95` |

The adverse script SHA-256 was `7a43a7e5947866bb7ec05fa83891c877a7f5c8499bdffe1eb6f8cf22c3330e50`.
Both lanes agreed on each failure after 1,336 record calls. The later
failures precede advisory evaluation. Warm withdrawal and recovery,
prior release history, the combined mutation review and repetition
on the protected candidate remain separate obligations.
