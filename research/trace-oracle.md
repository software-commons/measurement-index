# Prospective explanation and coverage cases

These are synthetic expectations for development only. I used the fixture and branch order in measurement-index at 8c332a1, the public interface in the engine README at a86b40ced8a6c064b47033a14bcfcbd16f16a35f and the interpretation contract and knowledge schema at efaa64c. I did not inspect reader implementation or tests, execute cases or review observed outputs. This sheet carries no evidence disposition or approval.

Start each case with a fresh research.common_example.example() document. Use Engine(document) with no approval for direct reader checks. Treat every successful direct output as unqualified. Use canonical sorted compact UTF-8 JSON with one final LF and SHA-256 for document, definition and input comparisons. Keep record source fixed across metadata variants.

## Explanation

For E1 through E4 use run with the operation and named inputs in the row. Check the full returned explanation against the selected definition, the input digest against the exact arguments and the operation digest against the selected definition. Require the identity to bind engine, dataset, edition, source, schema, rule edition and exact document. Trace the selected operation and relevant observations to fixture, revision 1, provisional, locator research/common_example.py. All references share this one evidence key. It cannot independently distinguish individual field reads. Check unresolved field identities separately. E2 has a decisive false value with a gap. E4 preserves the ordered comparison and its unknown equality. Neither gap licenses replacing null with false. E5 and E6 exercise run errors directly.

## Coverage

For C1 through C3 compare describe with the complete declared coverage including reasons, schema, exact identity and operation inventory. Check intrinsic and declared inputs and result profiles for read, find, fields, direct, closure, select and check wherever present. In C2 set scope to "Local diamond" and append "No remote records" to limitations. In C3 remove check, remove rule from requires and add rule to exclusions with reason "No standalone test". Keep select. C4 through C6 exercise construction before describe. For C6 require explicit contract refusal. The contract does not prescribe a Python exception class for a version mismatch. Distinguish this from E6 where the operation itself is unavailable.

## Host controls

E7 and C7 request current authorized output only. Model a cached receipt pin removed from the refreshed authorized set by explicit withdrawal. Reject before use without falling back to unapproved or historical results. No real release receipt is required. E8 uses the digest of a copy of check with only its explanation replaced by "Earlier rule." as the expected pin against the unchanged base definition. C8 pairs the base with a copy changing only scope to "Local diamond". Compare both canonical digests within one dataset and edition before choosing any document. Isolate each host check by assuming the other preconditions are satisfied. Record these four refusals as host decisions with no reader result. They do not test receipt verification, automatic withdrawal discovery, rule enforcement by run or package discovery.
