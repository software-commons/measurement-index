# Independent synthetic replay review

Measurement Index revision `a50514b5fe3ffd2e176a4282af7dbb8c9bd85044`. Commons Engine 1.1.1. The SHA-256 from `digest(encode(replay()))` is `e9a44d86d02a55568e3fc5ce1d172e9830207b28e50c91ea5dfeeadcc0d7428f`.

## Findings

I read the prospective oracle and Common interpretation contract 1.0 at `efaa64cf272f219f03ea78433f0db3d05182d8a3` before replay. I independently assigned 23 keys to the common fixture, specified the seven queries and interventions, and computed canonical hashes with Python JSON and hashlib. All 49 request and result pairs matched fresh engine executions. I verified operation, argument, document, source, schema and rules digests, trace identities and exact evidence entries. Reversal preserved values, gaps, trace keys and statuses across all 42 pairs, including 35 additional reversals outside replay. All five populated comparisons retained shared before revision in memory and in the order list.

The 49 cases produced 18 unqualified, 24 unresolved and 7 conflicting results. All lacked approval. Fourteen adverse operations returned null, traced only the affected operation and left unknown fields empty, including the unevaluated filter. Withdrawals produced unresolved status with withdrawn evidence. Conflicts retained conflicting status.

Each evaluated operation traced its own key plus the following items. All seven irrelevant data withdrawals stayed outside these sets and preserved semantics.

| Operation | Records | Facts | Links |
| --- | --- | --- | --- |
| read | b | both on b | b to a |
| find | b, c | none | none |
| fields | a, c | both on both | none |
| direct | a, b | none | b to a |
| closure | a, b, c, d | none | all four |
| select | a, b, c, d | revision on all | none |
| check | a | both on a | none |

The main distinction concerns closure. With b or the d to b link withdrawn, the returned list remains [a,b,c] with unresolved status. The oracle's [a,c] describes what the surviving branch supports. The engine supplies no separate supported subset. Similarly, direct keeps resolved true for the existing target, find retains both textual hits and read keeps the original record. These observations carry explicit adverse evidence. Empty unknown fields alone cannot establish support.

Comparison masks the affected right values and equalities with null. Withdrawing c.revision alone preserves shared equality. The evaluated filter retains d as unresolved and moves c there only for the c record or revision withdrawals. The rule loses its true result on withdrawal of a or a.shared. I found no unsupported affirmative decision when interpreting values together with status and evidence.

## Limits

This check reused the common synthetic fixture and installed interpreter. I inspected replay code and outputs before running the independent reconstruction. The prospective oracle supplies separate expectations. Exact trace composition and masking are observations of this version. The profile allows structural observations with gaps. This review covers no real evidence, release qualification, full suite or independent engine implementation.
