# Independent read-set review

The retained observation agrees with the current investigation inputs at `56f98f7eea3d19679249815499d4abb7506e1cbf`. I independently reconstructed the evidence paths and reverse queries from all 1,336 JSON records and the claim links using [this standard-library checker](read-audit.py). I compared all 37 subject pins and direct file sets to the earlier uninstrumented cold snapshots in `paired-3efb23b/cold/registry.json` (SHA-256 `bb334ec03a4470b34c407f97a50cecfc0f8da7a9d2a45bf11081f13e480554c5`). Run `python -B -S ../read-audit.py` at the repository root with the two evidence inputs in the parent directory. The checker reads local records and saved reports only.

The initial `read-closure.json` had SHA-256 `003c7691a279d9cd5066f0c6322a0bca824620112b24e488fd910d02729008c9`. Its subjects have SHA-256 `05ed25fc1ff4b072dfd15c4632b48c459263a86643f47a42ac75d4157d9eef22` under compact sorted JSON without a newline. They cover 4,124 file opens and 3,753 lookups. The setup separately read 547 reverse-index records. All expected subject files and query multisets agreed individually.

| Evidence relation | Present calls | Absent calls | Distinct present targets | Distinct absent targets |
| --- | ---: | ---: | ---: | ---: |
| Conflict | 0 | 434 | 0 | 186 |
| Dependency | 868 | 0 | 186 | 0 |
| Disposition | 469 | 1,982 | 186 | 822 |

The initial wrapper copied the dictionaries. Production inserts an empty list on first access to each absent conflict target. There are 186 first misses and 248 further accesses to these empty lists. All 434 describe an absent evidence relation. The revised wrapper (source SHA-256 `71f13cbfae684138e83c9c0ffa9e5ddefef20165e6c7c30ecc7604752fbac949`) forwards subscripting and records original membership, preserving that behavior. Its shared digest check covers the entire SCES namespace, including new reverse records even when no previous record existed.

## Scope of decision

The static boundary and observations support the current successful snapshot path. The independent traversal follows real record links, so an unexercised positive conflict or missing dependency on rejection still requires separate testing. CPython open, glob and scandir events do not cover arbitrary metadata probes, every interpreter or native access, transient changes or application behavior outside the monitored operations. The trace uses fresh coverage without progressive row edits. Historical full snapshot agreement checks this distinction for the observed data. It does not cover the outer eligibility, edition, assignment and publication procedures or establish equivalence under future code changes. Keep required full validation and test additions, removals and dependency changes separately. No decision reuse or release authority follows.
