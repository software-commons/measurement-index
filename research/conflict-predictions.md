# Prospective conflict predictions for Measurement Index

Scope is 14 synthetic development cases at HEAD `7c546eaf21db85689a8133018cb5416166c4a1fa`. I used the public contracts in `docs/{sample,populations,linear,covariance}.md` and request schemas in `schemas/domain/{sample,population,linear,linear-covariance}.schema.json`. The sheets `research/{sample,linear,covariance}-oracle.psv` supplied baselines and precedents for unavailable operands. This is a contract interpretation informed by those sheets. I did not inspect implementation or test code, execute requests, consult external sources or verify evidence. Under `AGENTS.md` these predictions remain separate from governed evidence and carry no release qualification.

Assume valid evidence references, matching canonical digests recomputed for changed requests, supported profiles, compatible units and otherwise valid inputs within budget. Paths below identify input locations using JSON Pointer notation. They do not prescribe output encoding, ordering, or exact error text.

## Count

Take a universe of a, b, c, d with b, c, d definitely eligible. Put a in both included and excluded for the same upstream predicate. Predict DataError from population accounting because a must occur exactly once across the three sets. No count follows from that request. Move a solely to pending and retain its conflict rationale upstream. This partition permits three confirmed members and one unresolved member. The target count could be 3 or 4 even with a closed universe. A proportion depending on this unresolved membership has insufficient support.

Sample count accepts only an eligible list and closure declaration alongside its profile, operation and references. It has no predicate partition, conflict field or reading table. Withhold a closed projection. If the confirmed IDs are sent with `closed=false`, predict insufficient support and no count, as in c03. A closed list of those three would conditionally count 3 while losing the unresolved decision. The reader cannot recover that omission from the list alone. No per-ID sample gap path is promised.

## Closed samples

Assign IDs alphabetically in sheet order. Replace the indicated entry with `{"status":"conflicting","reason":"opposed synthetic reports"}`. Keep all IDs, scale, method and other entries intact. For every row predict **insufficient support and no numerical result**. The schema permits this typed state. The sample contract requires complete support and does not specify a returned path format or guarantee a reason echo.

| Operation | Sheet row | Disputed entry | Why the requested result is withheld |
| --- | --- | --- | --- |
| max | h01 | /values/a | The observed tie at 9 cannot establish the full maximum or its contributor. |
| mean | a01 | /values/a | Three eligible readings require all three terms in the numerator. |
| median | m01 | /values/a | The central pair depends on the missing rank position. |
| min | l01 | /values/a | The observed tie at 2 cannot establish the full minimum or its contributor. |
| quantile | q01 | /values/a | Rank one at inverse empirical probability 1/4 requires the complete order. |
| sum | s01 | /values/a | Additivity does not establish the disputed amount. |
| weighted-mean | w01 | /weights/a | The relative weight affects both numerator and divisor. |

## Named coordinates and covariance

Use the corresponding baseline in each sheet. Replace each indicated whole cell with `{"missing":"conflicting reports"}`. Preserve axis and system declarations, all unaffected cells and the original unit metadata in the baseline record. Both schemas prohibit inline unit or units fields on missing cells. Leaving those fields there would make the request malformed. These operations receive a reason string without a distinct conflict type. They cannot adjudicate the reports.

For all six predict **missing** in sheet terminology, with no numerical result for the requested operation and visible gaps at the indicated locations. The covariance contract calls this insufficient support. The two covariance labels denote identity and nonidentity maps under the same propagation contract. Use a and b as the input labels.

| Operation | Expected gap locations | Dependency |
| --- | --- | --- |
| component | /vector/t | The selected key is t. An available x cannot supply it. |
| dot | /vector/t | The z sum requires twice the missing t coordinate. |
| zip | /left/t | Subtraction at x remains calculable in isolation but the full vector lacks t. |
| matmul | /right/t/a | The z,a cell requires this factor, blocking the full map. |
| covariance | /covariance/a/b and /covariance/b/a | The identity preserves the unknown cross term. Variances 4 and 9 alone cannot fix it. |
| propagate | /covariance/a/b and /covariance/b/a | For cross term u, the two variances are 25 + 4u and 13 − 2u. Neither is determined. |

Mirrored missing entries avoid a numerical asymmetry. No zero covariance, independence, or completion certificate follows. Unequal numerical cross entries would instead contradict symmetry and trigger DataError.
