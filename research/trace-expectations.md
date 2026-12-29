# Measurement Index candidate 2 trace expectations

Run `python work/trace-expectations.py` from the workspace root. It checks the candidate ZIP and case file by SHA-256, reads only knowledge.json and the case list, and emits one JSON array in case order. It uses the case inputs and operation names independently of the expected values. It does not grade result values, ordering, or publication readiness.

## Interpretation

In commons-policy, knowledge/v1/schema.json and docs/standards/INTERPRETATION_1.md define the document, evidence bindings and operation profiles. The operation declaration supplies the explanation verbatim. Every requested identity exists, all accessed fields have values, every visited target resolves locally and all threshold inputs are present. Thus every unknown list is empty. A failed comparison or empty search is determinate. The evidence inventory contains policy and provisional entries. These observations remain unqualified.

## Assumptions to review

The common profile does not prescribe an exact flattened trace key set or explanation serialization. This hypothesis takes the union of the operation evidence and evidence on every consulted record, observed field and followed link. It includes both sides of a comparison. Lookup includes returned links without fetching their targets. Direct traversal includes the root and resolved target identities. Closure includes the root and reachable prerequisites. Search and filtering include all 116 records, since omissions and exclusions also require support under docs/standards/ACTION_EVIDENCE_1.md, gate B. The rule and filter read only the revision field alongside record identity.

The gate does not specify whether a search trace must enumerate every nonmatch, whether a resolved target needs its entire record evidence, or whether structural identity alone suffices for projection metadata. This conservative union can include claims irrelevant to a particular decision. The specification record alone carries all 223 keys, so identical totals can conceal missing steps. An agreement on key sets cannot establish relevance or branch coverage. A difference in these conventions requires review before classifying it as a defect.

## Expected distinct key counts

In fixture order, lookup gives 7, 27, 223, 13. Find gives 223 throughout. Compare gives 35, 15, 223, 15. Direct, closure and select each give 223 throughout. The four checks interleaved with select give 7, 12, 27, 13.
