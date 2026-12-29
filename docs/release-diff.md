# Comparing two pinned releases

Use `measurement.release_diff.compare(previous, successor)` with two complete, foundation-first lists of [product inputs](product.md). The last package in each is the publication being compared. Supply pins, namespace mandates and any approvals independently for each side. Ordering is chosen by the caller, with no claim about chronology.

The reader resolves each closure offline. Both roots must have the same owner and dataset. A shared owner, dataset and edition must identify identical product content. A shared owner, namespace, local ID and revision must identify the same measurement entry and body. A rewrite fails the comparison. A changed projection or evidence locator can require review even with the same measurement body.

The result names the exact roots and gives two ordered change lists. Package keys pair the owner with the dataset and trace all imports, including foundation dependencies. Record keys combine owner, namespace and local ID and trace declared derivations. Each group carries before and after inventories. Missing sides are empty arrays. Record fingerprints cover body, entry, common projection and traced evidence. A single occurrence can move to a new edition unchanged. Multiple occurrences retain edition labels so swapping content between them cannot disappear during sorting. This may conservatively flag an entire group on republication.

Direct reasons are added, removed or changed. Dependent means reachable from a direct change along reverse edges from either inventory. Review both lists. A package policy or coverage change need not alter a record. Unchanged content cannot establish continuing authority, comparable observation circumstances or scientific validity. The report always declares inspection-only admission and unassessed compatibility. Evaluate those questions separately before use.

Run `python -B -m unittest discover -s tests -p test_release_diff.py` with the pinned Engine available.
