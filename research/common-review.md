# Common operation review controls

Run `python -B -m research.common_controls` with the [adopted reader](../docs/governance.md). Preserve stdout as bytes and require exit code zero. Reproduce from the exact source revision. The engine commit in the report is a requirement for the host to verify separately. The runtime version does not authenticate an installation.

[Case construction](common_cases.py) uses isolated variants of a synthetic four-record dataset. They deliberately reuse names and must never enter the same active inventory. The input manifest is the Python standard JSON encoding of the case ID to request map, sorted by key, ASCII escaped with default spacing and no final newline. Its transport digest is separate from the common canonical document and operation digests.

A fresh reviewer received that input map and the adopted contracts without the reader, earlier tests or results. The [answer sheet](common-answers.json) records expected status, value, missing fields and reasoning. The harness checks both pins before grading, preserves requests, responses and diagnostics, and separately checks explanation, identity, digests and trace. It retains comparison field order outside the sorted JSON object. The reviewer did not independently execute the candidate or certify the additional envelope checks.

Seven common kinds each receive six ledger controls and a conflict case. These 49 observations address 42 branch obligations. A matched control cannot close an obligation. Ranking and text composition are outside the synthetic dataset's scope.

| Branch | Decisive check |
| --- | --- |
| Supported | Exact ID before alias, folded label tie, both fields equal, direct edge, prerequisite order, three filter groups and threshold equality. |
| Counterexample | Ambiguous alias, literal wildcard, unknown equality, unavailable edition despite a matching local ID, cycle, empty match group and decisive false with a material gap. |
| Missing | The only operation evidence is insufficient. Withhold the dependent value. |
| Malformed | An unexpected field fails during the request with a diagnostic naming the field. |
| Unsupported | A required unfamiliar kind fails before evaluation. |
| Unauthorized | Withdrawal blocks the value. Receipt validity and replay require separate tests. |
| Conflict | Preserve the disputed evidence and withhold the value. |

The status for a decisive predicate with a gap and the encoding of an unavailable target by source ID and relation are reader conventions. The expected reasons explain the examples separately from the reader's declared explanations.

[Evidence traversal](review_basis.py) resolves candidate claims, dependencies, premises, conflicts, sources and recorded dispositions with byte digests. The report checks local artifact bytes against their pins and includes a path, digest, size and referring record list for each file. Inspect the methods, traces and reproductions in the original checkout. The official validator retains authority over registry checks. Links include successful result requirements even when rejected inputs cannot reach that stage. No selection or authorization follows.

Release still needs the actual projection and evidence inventory, independent execution, receipt and expiry checks, authenticated environment, protected decision and replay. A changed input or answer requires fresh review. Preserve original reports and disagreements.
