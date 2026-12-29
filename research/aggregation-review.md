# Finite aggregation review

The [supplement](discovery/aggregation-pass.md) covers four calculations.
At `826100d1d222f33ec6f1c1e74eb656b233f86693` separate research and
independent review runs inspected [JCGM 200:2012, 2.6 and Note 1](https://www.bipm.org/documents/20126/2071204/JCGM_200_2012.pdf#page=34)
for the procedure terminology. The two inspections share one authority.
The [local models](../sces/artifacts/methods/aggregation-1.md) and the
derivations supply the mathematical content. The [reproduction](../sces/artifacts/reproductions/aggregation-1.md)
was repeated with counts 6480, 1134, 81 and 288. Read the claim,
verification, disposition and dependency records under sces for the
conditions on each result. The method annex adds exactly four rows to
the preceding 23 and preserves the earlier rows byte for byte.

At `428315847f7c5d4c6be7f3fc6f755b995fec1d7f` a separate review compared
the [sample report](sample-dossiers.md) against the previous report at
`f05d2f33862023b9e61253083b4cf4881d1275b3`. The new report hash was
`7d32e8065e10eb9e9d5ce914024fc89e6be85168961a9000570cdd107bf7b135`.
The reviewer recomputed all nine affected outputs, checked contributor
IDs, request digests and the five-person partition, and found no changed
control receipts, predictions or conflict observations. Only w08 uses the
pooled deduction. The sum cases retain allocation as a limitation.

The reviewer challenged necessity language in the pooling link. A
partition with exact means and sizes guarantees recovery. An invalid
grouping can also yield a coincidentally equal value. The corrected
report has SHA-256
`31b4d52839aa8a7bb0134680c20d5a0ce954ec173c7e7dd37dbc969b6160ab11`.
Recursive comparison found only two copies of the updated use text and
the corresponding source digest changed. Its 80 receipts are associated
with 27 direct claims, 157 records and 28 artifacts. These are proposed
bindings. The review does not validate an external population, grant
scientific permission to use particular weights or approve publication.
