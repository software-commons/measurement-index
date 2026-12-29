# Reviewing MI-1 evidence inputs

Use the [pinned environment](../docs/governance.md) at
`c2cb91fd11498a96687dc413e1a3b3011b76c9d2`. From the repository root
run the following with byte-preserving stdout redirection.

```powershell
python -B -m research.candidate_inputs ../sces > ../candidate-inputs.json
```

Require success. The expected 495,741 bytes have SHA-256
`1bbe1bd43ace400e41e416259bef41c74aaaff497d821ba42520412a539595ad`.
A later eligibility failure must stop current use. Retain the old
report, its evaluation context and the underlying immutable revisions.
Never move the evaluation clock back to obtain a current decision.

## Reading the evidence graph

The report uses one pinned SCES assessment and one operation run.
It checks the [scientific investigations](impact.md), [operation
register](operation-reconciliation.md) and [reference replay](reference-replay.md)
against their exact digests. Look up a claim by its file path. Its
uses identify a subject and rationale, an operation and proposed role,
or a reference and specific definition digest. Follow the control ID
into the register for the operation branch, interpretation boundary,
original packet and complete receipt. Opening constraints apply at the
operation level. Preliminary leads are not substitutes for these roles.

| Basis | Distinct claim revisions | Uses |
| --- | ---: | ---: |
| Subject links | 194 | 405 |
| Operation proposals | 95 | 1,952 |
| Reference definitions | 28 | 37 |
| Union | 222 | 2,394 |

Shared premises account for the overlap. No weight, independence or
increased authority follows from repeated use. The union includes the
26 links to subject 21 with no closed basis for that subject. Its
holdout and the process and governance assignments remain open. A
successful test of a shared premise does not close its consuming task.

Resolve each disposition and dependency in records. Match its exact
bytes and inspect the conditions, counterevidence, permitted use,
revalidation date and review. The graph includes 222 dispositions,
256 dependencies, 444 verification records and 42 sources in addition
to the claims. The 99 artifact entries identify retained bytes, sizes
and owners. They do not confer redistribution rights. The exclusion
table accounts for all eight discovery-only and 15 superseded claims.
Keep their historical records in place. The report rejects a missing
premise, a different active revision, an unclassified exclusion or
any altered replay.

## Independent reconstruction

At the revision above, a separate reviewer reconstructed all 2,394 uses
from the claim links, register and reference files. The 1,186 record
hashes and all artifact hashes, sizes and owner lists matched. The 444
acquisition bindings resolved to 140 distinct events across 82 traces.
Each required event occurred once. Seventeen additional events in shared
traces belonged to excluded verifications. Preserve the full immutable
files without granting those extra events a role in this candidate.
This review did not regenerate the investigation projection, reference
replay or external eligibility check.

## Publication boundary

These are candidate inputs. The command cannot create an active SCES
selection, approve an operation, grant a reference qualification or
publish a release. Reopen all proposed uses at their actual scope. A
claim suitable for background theory may still be insufficient to
justify a particular predicate or conclusion. Bind the final selection
and reviewed distribution to the same source and exact approved checks
under the [adoption procedure](https://github.com/software-commons/.github/blob/efaa64cf272f219f03ea78433f0db3d05182d8a3/docs/adopt-knowledge.md).
The required SCES and action checks must cover the same candidate.
Independent approval of the exact artifacts must be authenticated
separately. Neither a successful build nor the repository's minimum
pull request review count establishes that approval.
