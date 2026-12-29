# Reproducing the combined operation review

Use the [pinned environment](../docs/governance.md) and the full checkout.
The operation register is provisional. It does not supply use authority.

```powershell
python -B -m research.operation_reconciliation ../sces > ../operation-reconciliation.json
python -B -m research.conflict_replay > ../conflict-replay.json
```

Use byte-preserving redirection and require zero exit from each command.
The first command obtains one fresh [brief run](operation-briefs.md)
and one fresh SCES eligibility assessment. It regenerates the following
five reports in memory, checking their full digests before joining them.
The command fails on drift. Preserve previous bytes and investigate
changes before proposing any revised pins. A prior join does not make
a new inspection or decision current.

| Proposal document | Operations | Regular obligations | Controls including direct conflicts |
| --- | ---: | ---: | ---: |
| [Common](common-dossiers.md) | 7 | 42 | 49 |
| [Sample](sample-dossiers.md) | 8 | 48 | 80 |
| [Scalar](scalar-dossiers.md) | 15 | 90 | 136 |
| [Series](series-dossiers.md) | 28 | 168 | 224 |
| [Coordinate and specialist](coordinate-dossiers.md) | 12 | 72 | 84 |
| Total | 70 | 420 | 573 |

## Reading the register

1. Find an operation by its op/ key. Its task records the question,
   route, subject prerequisites, challenge and investigation leads.
   Follow opening constraints even when no case uses that claim directly.
   The common report carries empty placeholders for the other routes.
   Those placeholders cannot count as a second assignment.
2. Follow each regular branch to its ledger obligation and each case ID
   to the global control table. Conflict groups have no separate ledger
   obligation. A null boundary means consult the profile. It never means
   all layers ran. Check origin, independent predictions and actual result.
3. Resolve the receipt in the named packet's receipts table, or in
   raw.controls for common operations. Hash the complete canonical row
   using research.scalar_controls.fingerprint. Read the enclosing system,
   input, expectations, result, restrictions and supplementary witnesses.
   Sample branches use controls where the other non-common families use
   cases. The common report indexes cases directly by branch.
4. Follow every proposed name through claims to an exact path, revision
   and raw SHA-256. Resolve the record within its own family, then read the
   source and premise graph, applicability, rights, limitations, challenges,
   invalidation triggers and edition checks there. Preserve each original
   role. A host requirement or caution cannot justify arithmetic.
   A bounded mathematical derivation cannot authorize a measurement.
5. The register leaves protected decisions and selections empty. Before
   use, follow the pinned [action review protocol](https://github.com/software-commons/.github/blob/efaa64cf272f219f03ea78433f0db3d05182d8a3/docs/protocols/ACTION_REVIEW_1.md)
   for the exact candidate. No success count establishes scientific scope.

## Independent join review

At `c86b02667228a649fe454934e7dda37087be0ade`, the 350,749-byte
register had SHA-256
`9b48bd04cc811d3571a98379acf17ba4447aad8a6e25e164b99e53be31107139`.
Rebuilding from fresh operation results reproduced those bytes.
A separate standard-library reconstruction matched the six input pins,
184 source hashes, 95 proposed claim identities and hashes, 1,951 role
references, one opening constraint, all regular assignments and 573
unique receipts. This was a review of the join. The reviewer did not
run the engine or determine the scientific adequacy of each proposed use.

Of the 573 controls, 543 have independent predictions. The other 30 are
[developer cases](scalar-static-review.md) with independent agreement
on the error class only. In 15 cases the reported path ended at /result
and the prediction extended to /args. In 15 it ended at /literal where
the prediction ended at /type. The register preserves both paths. Check
the exact diagnostic requirement before selecting any of these branches.
No discrepancy count for the complete release follows from these cases.

## Separate conflict supplement

The register counts 57 direct conflict cases for 56 operations, including
two for conditional selection. Its developer and absent lists refer only
to the frozen five reports. The second command checks the 14 operations
outside the direct set against [independent predictions](conflict-predictions.md)
committed at `581c7dde1957a75176b1414c4c3da89ac6d6de7a`. The predictor
read contracts and earlier answer sheets without reading the implementations
or test code. Seven sample inputs reuse existing developer probes. Count
uses a new population. Six named-coordinate cases use changed baselines.
Do not add 14 independent observations to the original count.

At `c2376e2e86e913047207fa8de0d739e9795d7f75` the 28,001-byte supplement
had SHA-256 `b2042e85e67a25cdc3b8fead23c50ae42eaf0b79ebd028bd10b5f47c6d4b3a23`.
The first harness run looked for request on covariance responses and
stopped. Binding those responses by their model digest corrected the
harness. All 14 cases withheld the dependent numerical result.

- A contradictory partition failed. A pending member left three confirmed
  IDs and one undecided. A deliberately lossy closed projection returned
  three conditionally. It cannot justify the target count. Retain the
  original membership decisions and closure proof.
- Seven summaries preserved typed conflicts in required readings or weights.
- Six operations preserved disputed cells as missing with a reason. The
  reader cannot decide which account is true. Keep the original units
  in the baseline and axes. Inline units on a missing cell violate the
  request schema. No zero fill or covariance completion is licensed.
