# Candidate 2 common operation decisions

This decision covers the seven common operations of the [second
projection](projection-review.md). It accepts bounded readings of the
controls. No admission, active selection, execution of domain methods
or certification follows. The original investigation ledger remains
the denominator for subsequent protected decisions.

## Evidence and disagreements

The [independent assessment](common-science.md) reopened the governing
contract, checked 126 records and adjudicated [49 controls](common-science.psv).
Read each decision against the synthetic dossier's raw controls, including
field_order on comparison. Forty-eight role assignments stand as proposed.
Narrow the supported synthetic rule. The reviewed conjunction claim
does not prove the all-true result. Keep that result as a reproducible
observation only. The candidate uses an inclusive integer threshold
without the conjunction. Require equal threshold operands, type, order
and fields for reuse of the integer-order claim. Exclude all conjunction
and decisive-operand claims from this projection's rule decisions.

The [adverse expectations](projection-adverse.md) preceded the altered
executions. The predictor saw the baseline answers. Twenty-seven of the
28 predictions agreed using explicit null for an unknown revision. The
first traversal run stopped the harness. The local dependency relation
cannot contain the proposed external edge. Keep the rejection in
op/traverse/counterexample under authority-dependencies from the
closure operation. This opening constraint applies to the whole document.
At op/traverse/external the traversal and link instead use remote.
The result retains the unresolved link. The contract determines locality
and non-substitution. Exact timing and diagnostic text belong to this
reader. Both calls are counterfactuals on common documents without MI
attachment admission. Neither can be served as a changed edition.

A [separate execution](common-reexecution.md) reconstructed the challenges
and reproduced all 49 synthetic responses and 29 additional responses
after aligning the external dataset name. Retain the initial differences.
The seven supplemental conflict calls and seven withdrawal calls in the
projection review remain separate from these 29.

## Reading the decisions

Start with decisions keyed by operation and branch. Resolve synthetic
through the canonical control hash in the common dossier. Resolve
observations by hashing individual canonical runs, counterfactual
entries or adverse runs. Each supported entry includes four unchanged
calls, including rival readings. Conflict and unauthorized identify
altered authorities. Missing means an insufficient authority here.
Withdrawal shows withholding only. It cannot test actual receipt expiry
or host reauthorization. A separate reader must still establish those.
No exact diagnostic string is a universal scientific requirement.

For each role resolve the exact revision and use restrictions from the
common claims table and binding labels. The branch roles are a review
mapping over the operation-level union. The coupled rejection draws
its authority from the dependencies binding. The response role applies
only to completed calls. Host roles are duties, including conditional
receipt checks. Never count them as observations. No inference about
compatibility follows from equal metadata.

| Kind | Accepted scope and limits |
| --- | --- |
| get | Exact record identity with retained observations. Two colliding aliases cannot select a record. |
| search | Literal folded membership and ordered local results. Require the separate omission audit. |
| compare | Declared metadata fields only. Explicit null leaves equality unresolved. Recover field order from the declaration and verify it before serialization. |
| traverse | Direct needs links subject to global locality. Remote challenge uses an isolated relation. |
| dependencies | Local sorted prerequisite order with root excluded. A back edge prevents opening. |
| filter | Partition the fixed record population by revision. Gap handling applies to the challenged population. |
| rule | Test one revision against the same threshold. A null revision yields no Boolean decision. |

## Reproduce

Follow the [projection replay](projection-review.md) first. Use byte-preserving
redirection in a fresh workspace with a proposal-baseline directory.

```powershell
python -B -m research.common_dossiers ../sces > ../proposal-baseline/common.json
python -B -m research.common_challenges ../mi-candidate-second.zip > ../common-challenges.json
python -B -m research.common_assessment ../mi-candidate-second.zip ../proposal-baseline/common.json ../projection-review.json ../common-challenges.json > ../common-assessment.json
```

Expected assessment SHA-256
`efe8705efd5137493902467d1da69079994b84cfa55f6869c37d5355245b757d`.
For independent replay place copies of common-reexecution.py,
projection-adverse.md and second-cases.json from research beside the ZIP.
Use clean pinned engine and commons-policy checkouts at that same level.
Regenerate the exact synthetic request file from the index root.

```powershell
python -B -c "import json,pathlib; from research.common_cases import cases; pathlib.Path('../common-inputs.json').write_bytes(json.dumps(dict(cases()),sort_keys=True).encode())"
python -I -B ../common-reexecution.py
```

Run with Python assertions enabled. The independent script SHA-256 is
`bbf71ee2a7780a66c6535dfb88b31251beafa5da72f3f33d4054b7d209bcf1fd`.
The script checks the installed Engine source against the checkout.
Renew affected review on changes to source, authority, claims, reader,
evidence, methods, response conventions or candidate bytes.
