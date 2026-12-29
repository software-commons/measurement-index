# Evidence uses for the successor

Keep the original candidate, allocation, investigation and evidence records.
The successor must bind individual uses to their roles. A record-level
list identifies which claims occur somewhere on a record. It cannot
justify assigning them to another field or branch.

## Reconstruction

Follow the [reference assessment](reference-assessment.md) including
its [branch inputs](branch-decisions.md). Keep all five family files,
candidate-inputs.json, branch-decisions.json and reference-assessment.json
in the same directory outside the checkout. Using byte-preserving stdout
from the repository root run

```powershell
python -B -m research.use_resolution .. > ../use-resolution.json
```

Expected SHA-256
`78244d15a2bdb1569f90d833f254c148fa0bff68e47a72063191cb98673a6e09`.
The [resolver](use_resolution.py) reads pinned decisions, reconstructs
the governing dependency graph and verifies records and artifact owners.
It cannot grant authority, substitute for fresh eligibility or attest
that an implementation enforces a proposed restriction.

| Original use | Proposed retained | Withheld | Reason |
| --- | ---: | ---: | --- |
| Subject | 403 | 2 | Source reinspection unresolved for 08 and I |
| Control | 1,919 | 32 | Exact role removed in family review |
| Opening | 0 | 1 | No conjunction on the product rule |
| Reference | 37 | 0 | 17 within original scope and 20 with binding narrower wording |
| Total | 2,359 | 35 | 2,394 original occurrences |

Resolve each occurrence by claim path and zero-based original_index in
the immutable input's uses list. Retain the reason and decision on each
reference. On narrow, the operative use is the narrower wording. Resolve
each control by its key to the receipt, decision, roles, rationale and
assessment digest. A control may have no retained premises. Its presence
alone supplies no evidence. Retain the dependency rejection on the
traversal counterexample. No independently observed external traversal
follows from the shared relation failing closure.

The withheld list preserves original roles and their individual limits.
Do not turn a withheld rationale into an affirmative premise. Four claims
lose every proposed use, including aggregate-allocation, both conjunction
claims and sensitivity-units. No statement about the truth or withdrawal
of the source follows from exclusion. The remaining 218 claims reach
1,164 records and 99 artifacts, with 1,107 distinct record and claim pairs.
Rebuild the active graph from these retained links. Earlier identity
allocation lists are historical.

## Independent check

A separate read-only reviewer reconstructed the slot map from candidate
inputs and family roles on d7aa9d5 before seeing the resolver. For each of
115 slots with uses, sort and deduplicate the retained claim paths. The
canonical Engine encoding of this object has SHA-256
`ff4fb7a89d01050a90d0bfafc1dfbad5af87d40ec6da4c593887e62ea46127b9`.
The reviewer checked 251 dependency edges, including 33 claim targets
within the retained set, then compared all 2,394 occurrences with the
output above. The joint test also consumes each original occurrence once.

The same reviewer accepted the following exact proposed texts within
their finite descriptive scope. The resolver preserves review_required
on proposals so later publication review remains necessary.

| Subject | Proposed UTF-8 SHA-256 |
| --- | --- |
| 08 | `27f2e9e134b7b80b344f5f1ed4ec86d1922fc4f9219bb46a7af7fef732614849` |
| I | `8b55844f5f26e574c4444adade3e904eb1b79909d3f3e6dca06cebad0158159d` |

The same partition yields a group-weighted mean of 1/2 and a member-weighted
mean of 3/4. This example cannot identify a treatment effect, prove
independent replication or justify inference at either level. Keep these
texts distinct from the original reviews. This is a summary of a bounded
development review. Authenticated publication evidence remains separate.
