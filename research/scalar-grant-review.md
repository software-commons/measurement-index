# Independent scalar grant replay

I checked measurement-index c1110d8f5db236466d2800d3747ad8146a78444f offline with ../mi-env/Scripts/python.exe -B (Python 3.13.5). The unmodified research.scalar_grants.report() returned 15 tested and 0 failed. Its digest(encode(report())) was `6494c54e05464a6635ddbe646e36eddc44190e2a99c52c57c41774d4aca75baf`. An instrumented replay returned the same digest.

I joined the two research PSV files by case ID, reconstructed 30 program and input documents independently and compared sorted compact JSON with a trailing newline and hashlib SHA-256 against the reported requests and answers. Using fractions.Fraction, exact comparisons and Boolean operations under docs/expressions.md and docs/exact.md, I obtained these values in original and replacement order.

| Operation | Original | Replacement |
|---|---|---|
| add | -2/15 | 0 |
| subtract | 1/6 | -1/2 |
| abs | 13/17 | 0 |
| multiply | 10/9 | -1/6 |
| divide | -3/4 | 0 |
| power | -32/243 | 64/729 |
| eq | T | F |
| lt | F | T |
| le | T | F |
| gt | F | T |
| ge | T | F |
| and | T | F |
| or | F | T |
| not | F | T |
| if | -5/8 | F |

All 30 typed predictions, document hashes, node counts, steps, ordered visits and empty gap lists agreed. Power cost five and six steps by bit length, population count and inversion. The conditional visited guard then branch 1 or 2 respectively. Its skipped typed absences remained bound. The replacement changes the conditional result type, assuming one reader and use supporting both.

I wrapped the evaluator to record its actual two byte arguments. All 15 calls were exact originals, one per operation, with no replacement calls. All original calculations matched in full. For each operation I rebuilt the complete scope under docs/operation-admission.md, hashing the seven reader files, inspected entry, body, receipt and request, and checking the document against the inspection and receipt. Each inspection identified the declared synthetic-methods dependency with historical lookup and features present. Start and finish agreed on historical admission at 2026-01-01T10:30:00Z. The unchanged approved decision named the original scope. Only the input digest changed within each replacement scope. Replacement entry and crossed finish agreed on withheld admission, unauthorized outcome and different-scope as the sole issue. Neither returned a calculation or value.

I found no discrepancy in these controls. Changing just the crossed admission in memory caused matches to reject the trace. Changing just the alternate prediction for if to true still passed matches. The matcher checks the released original and denial traces only. The replacement values above are independent counterfactual calculations. The probe reuses one admitted start and retains its successful calculation alongside separate refusal traces. It does not test a host discarding private state, live revocation, independently refreshed trust, or a newly issued replacement decision. This synthetic development review confers no current use authority or scientific qualification. I ran no campaign or full suite.
