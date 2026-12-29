# Investigation dispositions

Rebuild the [scoped rows](obligation-review.md) and run from the root
with the pinned reader in a byte-preserving shell.

```sh
python -B -m research.dispositions ../rows.json > ../decisions.json
```

Require SHA-256
`e27cacbba27eeb393116650a0124448542dedd52ed24e505d5f27b328f794d50`.
The [checker](dispositions.py) verifies the ledger and [input inventory](dispositions.json),
reconstructs each selected scope, checks the parent bindings and refuses
a holdout, duplicate or missing premise. A basis is the canonical digest
of the relevant file-to-digest map. Read the row's scope together with
that basis and its named decision. Never infer current authority from
historical closure or interpret this view as the selection.

| Status | Count | Interpretation |
|---|---:|---|
| historical | 84 | Earlier investigation assessments. Read the [amendments](amendment-review.md) before relying on a premise. |
| conditional-investigation | 385 | 54 operation roots, 324 regular branches and seven references. Conditions and exclusions travel with every result. |
| pending | 115 | 16 operations and 96 branches, the independent holdout subject and two dependent searches. |

The [elapsed decision](elapsed-decision.md) covers 15 rows and
the [finite decision](finite-decision.md) covers 48. The independent
reviewer rechecked the corrected finite decision at SHA-256
`28d3914171066dd8429b4239435049c08e667ecccc06dfbaadc0f1836337bb8b`.
The [five additional families](operation-decisions.md) cover 322 rows.
The 385 findings apply only within the stated scope of the checks.
They leave the original 500 open entries unchanged in the historical
ledger. This view grants no operational authority. Protected review,
source currency, active selection and downstream challenges remain
separate obligations.


For the five new families run the [reader replay](reader-replay.md)
first, then require the following trace digest.

```sh
python -B -m research.operation_decisions ../third.zip ../rows.json ../controls.json > ../trace.json
```

SHA-256 `9c5485453df63244d95d5b9e1c39c284431685c4e7a68673a9c8748370e29764`.
