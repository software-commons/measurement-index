# Incomplete covariance comparison correction

The [mathematical review](math-review.md) identified a previously
unmetered rational comparison. On the source at
085e574915276800467f16b2009213f9a1d5b0d1 a known pair with variances
2^4095 and 1 and covariance 1/2 in an incomplete matrix consumed two
calls and passed the pair check. The comparison of the products
requires 2^4095 times 4. That exceeds the exact intermediate limit.
No numerical estimate was released by that path. The old response
cannot be relied on for a portable refusal or resource accounting.

## Current behavior and scope

Use the [corrected order](../../docs/covariance.md). A fully specified
pair in an incomplete matrix charges two multiplications and an exact
comparison. The same meter includes unit processing. Exhaustion before
dispatch takes precedence over an arithmetic error inside that call.
A complete covariance still follows the triangular elimination order.
Apply this change to callers of the same validator, including agreement
and uncertainty, whenever this path is reachable. The [quantity rule](../../docs/quantity-methods.md)
clarifies the existing identity power check. Its implementation did not
change. These corrections concern computational support and reproducible
interpretation. No new scientific evidence is selected.

The [independent predictions](pair-oracle.md) were prepared before
implementation review. The principal reproduced the baseline failure
before editing. On 2026-12-30 UTC Codex execution /root/pair_oracle
reported agreement by static review on all eleven rows, the shared
meter, complete order and power rule. The reviewed adapter and guides
have the exact CURRENT hashes in [the builder](domain_reader.py)
whose reviewed SHA-256 is
`1de0138429aa202f2f1547d0b77bbed4188b2236e806f275732134607f3181ea`.
The reviewed [controls](../../tests/test_pair_limits.py) have SHA-256
`b53036c8bfc848f7fdea74ad3e251b3c897973a345fc8764ccb557b7df4f6bf3`.
Run them with `python -B -m unittest tests.test_pair_limits`. The
reviewer did not attest execution or later changes to the installation
checks. Keep unexercised predictions separate from observations.

## Installation and replay

The candidate and distribution now have 252 members. The outer inventory
binds domain.zip, SHA-256
`00ff05123d77dd96d68a48959ac40bc8a1c0da86a6179a2ed3969df4e34ae2ed`.
It is a separate installation for domain methods. The domain manifest
binds the predecessor and every implementation and guide. The two
current guides in the reading copy match this installation. The old
library.zip remains bound by the routing and structural records for
the seven reference methods, whose two operations do not use this
comparison. Never substitute the new adapter for a routed reference
library. Never grant current domain use on the strength of a decision
for its predecessor. Refresh the applicable operational review, exact
installation, resource tests and authorization before any reliance.

The [offline check](companion_check.py) verifies the corrected ZIP,
opens it alone and runs the public propagation path at both comparison
limits. [Materials](materials.py) reconstructs it from the source and
compares historical members separately. In a new inspection copy only,
restore the three original files under the pinned legacy digests before
reproducing old findings. Both full and incremental comparison must
account for these substitutions. Use the original commit and original
tooling to replay earlier 251-member kits. Retain the earlier
[resource observations](reader-limits.md) only for that installation.
No prior approval, replay or stress observation qualifies new bytes.
