# Independent inspection of the two-period parity run

I checked the saved 154a and 154b outputs using Python standard-library
code without imports from the project. I also inspected the driver,
reader changes and selected copy. I did not run the builders, execute
the policy, authenticate remote custody or authorize reuse.

## Identity and failure

The configuration names source 023d239b172d4e75501a1078b4f13e6278dc2f76
and detached candidate bc2ff1953ca9009f0e4de8c8f156329b9780303c.
The cold 154a file has SHA-256
30c90af025cf25f07606f4d59e7110c05b0cc1de4049fecc89339095b90fb304.
Both paths reported an unmapped claim revision. Status was 1 and the
warm log was empty. This failed run cannot count as a passing pair.

The 154b worker SHA-256 was
61a6c9defaa6d9835861e554c33aeb335fc5b0e39bd65c7346a0e5fc3ca7d256.
Only edition_parity.py, selection_parity.py and shadow.py differed in
the recorded top-level reader maps. I matched all three to the reported
input digests and the new verifier files. The worker placed these files
in a separate verifier copy. The 2,769 selected inventory entries agreed
across both runs and with my independent enumeration of the retained
checkout including directory markers and excluding Git metadata.

## Reconstruction

I separated the three selection files and the ten structural records
and artifacts by name. This recovered 1,441 historical SCES files.
I reproduced the registry, discovery and implementation digests and the
selected inventory digest. Restoring eleven inspection test aliases and
rebuilding the directory set produced 2,764 entries and SHA-256
4fec2cb90765d514c0086a11527523c2a38fde466f44cc5257b6cac5235976db.
All snapshot graph file hashes matched that reconstruction. The union
of claim links for 584 obligations matched all 245 historical claim paths.
The structural claim was eligible and appeared once in each 219-claim
build. Its recorded subject matched the structural artifact digest.
The two build records agreed, bound the retained claims and report
hashes and matched the earlier run's build records.

## Comparison

| 154b output | SHA-256 |
| --- | --- |
| Cold | 801a40f22eaebe8152d02874c526693f30cc3d593861a52687355486557f41f9 |
| Warm | 178956d671c703948651eae05f7f36292b2711417bd0c70fd0efa0a5d253dcd0 |

Status was 0 with empty stderr. Both summary lines matched the raw log
hashes, counts and durations. The full and trial results were equal in
each phase and their canonical result digests matched. Only the assessment
time differed between phase results. Both batches covered 1,450 history
entries by count. Each full path recorded 2,684 checks, once per record
in each of two stages, and no schema witnesses. The cold trial checked
all calls. Warm calls matched the full calls with only the action changed
to reuse. All 1,342 witness entries matched the result input map.
The full lanes and cold trial rebuilt all 37 investigations. The warm
trial rebuilt none. The prior and current graphs agreed. I independently
recomputed every recursive certificate from its node and parent pins,
and every snapshot digest matched its expected graph value.

These findings concern one unchanged local selection and its stated
reader and environment. They cannot rule out a shared error, prove
equivalence after a change, establish scientific sufficiency, verify
the complete distribution or substitute for fresh checks and independent
review of the actual protected candidate.
