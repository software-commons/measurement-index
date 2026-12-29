# Prospective synthetic release comparison

These predictions use the release comparison and product documents, synthetic publisher and series contract at 14ffaa5. They specify development controls only. They make no claim about scientific validity, approval, release qualification or continuing authority.

## Construction

Use research.product_example constants and constructors. The ordinary units package has dataset units, owner unit-publisher and SYSTEM. The formulas package has dataset formulas, owner formula-publisher and PROGRAM with the exact external units pin as both foundation and basis. Use methods as the only namespace. Both editions start at 0.1.0. Pass units before formulas, with formulas last. Units alone means a single input with units as root. Use independent trusted inputs on each side and no approvals.

Start fresh for each case. For republication set only the product edition to 0.1.1 in addition to the stated edit. Preserve schema and rule editions, record revisions and bodies. Rebuild affected canonical files, manifests and trusted pins. Never reuse a stale input digest to manufacture a failure. For malformed or unsupported inputs retain the stated defect during rebuilding.

## Expected observations

For every success verify the exact previous and successor root identities including digests, inspection-only admission and unassessed compatibility. Require precisely the listed groups, each with the corresponding before and after occurrence, and no extras. SYSTEM and PROGRAM stand for the example IDs in that order. Use each package's owner and dataset for package keys and the publishing owner, methods and ID for record keys.

1. R1 uses identical two-package closures. Both change lists are empty.
2. R2 uses units alone on both sides. Include PROGRAM in units under unit-publisher on both sides using the example formula body and a local dependency edge to SYSTEM with null external. Keep foundation null. Republish with the common SYSTEM label changed from example to revised. Only SYSTEM has a changed record fingerprint. PROGRAM requires review through its basis edge. A single occurrence moving editions gives no direct reason for PROGRAM.
3. R3 uses units alone without PROGRAM. Republish with fixture locator changed from research/product_example.py to research/alternate.py, retaining revision 1 and provisional status. The path is a synthetic string. Only traced evidence changes among SYSTEM fingerprint components. A body-only comparison would miss this change.
4. R4 starts with the ordinary closure. Supply just its unchanged formulas input on the successor side. Fail resolution even if the previous side has the exact missing input.
5. R5 uses units alone. Republish after replacing the common SYSTEM body_sha256 fact value with 64 zeroes. Keep the actual attachment hash correct in the manifest.
6. R6 uses units alone. Republish with the profile object's profile value set to measurement/product/2. Keep the common schema ID unchanged. Expect UnsupportedOperation before handling broader data errors. A missing computational feature for derive would address a separate operation.
7. R7 uses the ordinary closure twice. Change only the caller-supplied owner of the successor units input to formula-publisher. Leave archive, trusted digest, namespace, root and import unchanged. Unauthorized here means a structural mandate mismatch only.
8. R8 uses units alone. Change coverage.scope to Revised synthetic scope without bumping the product edition. Independently pin each otherwise valid archive. Reject the cross-input identity conflict even though record inventories would agree.

For R4 through R8 require failure with no comparison report. The sheet names the cause of rejection. It does not prescribe error wording or require separate exception subclasses for structural errors. No withdrawal decision is inferred from a changed locator.
