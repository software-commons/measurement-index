# Independent review of synthetic explanations and coverage

I inspected measurement-index 4183ea5d43d7fa3512c5fc7e27c7995886c69f65, research/trace-oracle.md and .psv, research/trace_controls.py and the common fixture (unchanged from 8c332a1). I used the engine README at a86b40ced8a6c064b47033a14bcfcbd16f16a35f, the common interpretation contract 1.0 and knowledge/v1/schema.json at efaa64cf272f219f03ea78433f0db3d05182d8a3. All seven installed engine module texts matched the local engine checkout. I ran the 16 cases locally with mi-env Python 3.13.5 -B and engine 1.1.1.

I rebuilt requests from the reviewed fixture and case descriptions, inspected complete returned envelopes and checked them against independently assembled expected objects. I recomputed canonical compact sorted UTF-8 JSON with final LF and SHA-256 using json and hashlib. Every request matched before and after execution. All outputs matched, including types, identity and trace, with the following interpretations. Exact diagnostics, profile names and status strings are regression observations for this version. The prospective expectations do not specify all such details.

* E1 and E3 check minimum 2 for a and b. Both are shared. Revisions 2 and 1 give true and false with empty gaps and status unqualified.
* E2 checks d at 2. False shared decides the conjunction even though revision is unknown. E4 compares d to a. Shared is false versus true with false equality. Revision is null versus 2 with null equality. Both report exactly d.revision as unknown and status unresolved. The prospective phrase about unqualified output describes lack of trust. As a literal status requirement it would fail. Approval is null throughout and describe has no status member. The contract preserves gaps even for decisive answers and the README illustrates unresolved without approval.
* I verified the live E4 Python value keys in declared order, shared then revision. Sorted canonical object bytes lose this ordering. Check live iteration independently on replay. The declaration array retains its own order.
* E1 through E4 bind the precise arguments and selected definition by digest, copy its explanation and repeat the exact identity in the trace. The single fixture key resolves to provisional revision 1 at research/common_example.py. This cannot prove separate reads of each field.
* E5 rejects boolean true as an integer at run. E6 rejects rank with empty arguments as unsupported at run. Neither returns a decision.
* C1 and C2 describe all seven profiles and four records. Local diamond and the added No remote records limitation change only coverage and document digest in the description. C3 drops check and required rule, adds the No standalone test exclusion and retains select alongside the other five operations. Document and rules digests change. I checked exact fields, exclusions and reasons, operation explanations, intrinsic and declared inputs and result profiles. Record source remains constant.
* C4 missing coverage and C5 scalar limitations fail validation at construction. C6 rejects contract 2.0 as unsupported at construction. No description follows. The particular exception for C6 is implementation specific.
* E7 and C7 reject a withdrawn cached synthetic pin with empty current grants. E8 rejects the earlier explanation digest. C8 rejects two distinct documents differing only in scope for one dataset and edition. All four returned host denials only, also verified with an assertion on any Engine construction. No real authorization refresh, receipt validation, discovery, fallback, or reader enforcement of a caller's stale pin was tested.

The two LF-terminated pin files contain digest(encode(value)) for request and execute respectively, cross-checked with the independent encoder. File SHA-256 values follow.

- trace-requests.psv fc2af3f939563a9b5ccf794da12dd433703f69c55bcfaf1a91a7699dceabc4bf
- trace-results.psv 97630480a763d9d1bf2967796d999740d353ff542df73fbd668249d8d137edd9

This bounded development review covers synthetic regression behavior only. It carries no evidence disposition or release qualification. I ran no campaign or full suite.
