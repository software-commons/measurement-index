# Common dossier review

I reviewed measurement-index 04e4cbdbe9d423001c7aadd2302faa1619b82e73 as a synthetic development proposal. I opened the Git object for docs/standards/INTERPRETATION_1.md at efaa64cf272f219f03ea78433f0db3d05182d8a3 before examining the dossier implementation. Git blob 49d99604aa980fa9769966a7057fa786a3e0eaec contains 6,631 bytes. Its SHA-256 05f84195ba676192d8f8932dfe0b6d80e96176a9313fb92b5f3261a883e4ba5b matches commons-interpretation-1 revision 2. I used the local SCES checkout at ab26f278422772f2d9e5d4dd016407d14372a710 and read its standard and protocol.

From measurement-index I ran the following local reproduction.

```
../mi-env/Scripts/python.exe -B -c "from research.common_dossiers import *; print(digest(encode(report(Path('../sces')))))"
```

The report SHA-256 was 56abc55aaee4f53c6f3ac91603c2766fa9ce37c8ff8ae16c3a8877be980340a7. Independent sorted compact UTF-8 JSON encoding with one LF and hashlib reproduced it. I recomputed the six digests per control and checked assigned labels plus remaining leads against each raw claim list. All resolved. I compared the 21 claim statements with the cited lines of the original contract. The citations support the scoped constraints. I found no conflicting role assignment within this proposal.

Seven of 70 operations have cases. The 42 ledger controls and seven supplemental conflicts all matched. Nine invalid and seven unsupported requests carry no response obligations. The other 33 results retain traces and approval constraints, including 19 unresolved, seven conflicting and seven unqualified results. Every dossier leaves selection and protected decision empty.

- Lines 9, 15 and 37 support rejecting extra inputs and unsupported kinds. Ambiguous lookup and cyclic dependencies also fail, with reader-specific diagnostics.
- Lines 11 and 19–25 support direct lookup, literal search, ordered comparison, unresolved external traversal despite a local name collision, local prerequisite order, typed rules and the filter partitions. Lines 29 and 33 support retaining a decisive false together with the missing revision on d.
- Lines 7, 15, 33 and 35 distinguish canonical digests, result trace, approval, exclusion and host replay duties. The host entries for historical time, receipts and refresh are conditional obligations only. Withdrawal exercises none of those mechanisms.

## Remaining limits

The one fixture key covers operation, record, link and field evidence together. A change cannot isolate operation evidence from the other uses. Insufficient evidence and withdrawal do not simulate a physically missing record or an expired authorization. The contract's exclusion principle leaves the exact returned status and withholding behavior to be checked against the reader. The get premise addresses identity resolution only. No specific proposed premise establishes lte evaluation or the full conjunction truth table. Changed edition bytes, all alias matches, scientific compatibility and other ledger challenges remain open. Synthetic inputs reuse dataset and edition across different documents. Ranking and composition are expressly excluded.

This review used local sources only. It does not authenticate the installation or upstream acquisition, independently qualify registry records, certify scientific applicability or authorize a release. I did not run a campaign or the full suite.
