# Reproduce the reviewed offline candidate

The [obligation reconciliation](obligation-review.md) adds an optional
external report covering all 584 review obligations from the same build.

Candidate 3 is a pre-seal inspection product. Its source snapshot
`e8ccc98af946806019e345fcdf40100d31c72f14` contains the reading rule,
body compiler and all governing inputs. Use the build tooling from this
checkout and the [pinned environment](../docs/governance.md). Keep the
environment and outputs separate from the source tree. Supply the two
policy checkouts at their respective commits and use a byte-preserving
shell. Both ZIP paths must be new.

```sh
python -B -m research.scoped_package ../sces ../third.zip ../second.zip
python -B -m research.scoped_review ../third.zip > ../third-review.json
python -I -B ../commons-policy/tools/qualification/knowledge.py ../third.zip research/third-cases.json --fixture
python -I -B ../commons-policy/tools/qualification/knowledge.py ../second.zip research/second-cases.json --fixture
```

For a second pass use distinct paths. Compare the two pairs of archives,
build receipts, scoped review bytes and fixture reports exactly. The
[protected workflow](../.github/workflows/domain.yml) performs both passes.
The builder uses a fresh evidence check. Earlier bytes and decisions remain
available for historical inspection if a current eligibility check expires.
An expired premise cannot be promoted by reproducing a historical digest.

| Object | SHA-256 |
| --- | --- |
| Previous ZIP | `45f986294e01b33db1fa7cfb76a4e341aa0ae08cfb940d811ab429dd8ad15f9c` |
| Reviewed ZIP, 2,726,067 bytes | `815480e1575182a2faea5ac686ca72d2594d56774e7a47d860dddf80f2cf898b` |
| Reviewed knowledge document | `f87fb3223169a304f3e6d11478cd301574c95e742b8d3ca39a18b3761810e05b` |
| Scoped review output | `13e80ce6801ca1a7a8d84a7eb08fd7657db860d8475d32cea4e264595153fee8` |

## Reading and checking

Follow the [reading rule](../docs/reviewed-foundation.md) with independently
obtained pins. The [body audit](reviewed-bodies.md) covers 116 transitions.
The package reconstructs the [use decisions](use-resolution.md), exposes
218 provisional claims and keeps 2,359 individual uses. The historical
input manifest preserves removed applications. The specification contains
the retained inventory. The reader checks projected evidence per field and
the narrower meanings within each field. Subject 21 remains pending.

The [independent predictions](third-oracle.md) cover 28 responses. For
traces, reuse the prior reviewed evidence keys restricted to the new
ledger, independent explanations and unknowns. Recompute the complete
search population separately. Verify every actual response, including
its input, rule, trace and document identity. The cases labeled conflict
exercise challenging inputs. They use unchanged evidence. Test
a conflicting and a withdrawn authority separately on each of the seven
positive cases. Keep all 14 results separate from the original archive.

The shared validator runs in fixture mode. This exercises the common
projection without an active publication. Distribution still requires
fresh SCES qualification for the final source, approved output bindings,
protected review and the independent sealed exercises. No registration
or downstream execution is required to reproduce this development check.
