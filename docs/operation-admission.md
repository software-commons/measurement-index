# Authorizing a named operation offline

Use [structural inspection](product.md) to inspect a definition even
without use authority. For a reviewed use call
`measurement.admission.admit(inputs, key, operation, raw, use=..., installed=..., semantics=..., computations=..., decision=..., trusted=..., replay_at=...)`.
This check neither executes a formula nor qualifies the operation.
It can support independently installed readers, including readers for
owner-defined operations. It loads no executable extensions.

## Binding and control flow

1. The host authenticates [product inputs](product.md), distribution
   bytes, owner and namespace mandates, installed readers and the evidence
   for this context. In installed, map an exact operation name to the
   qualified ID, revision and SHA-256 of its installed interpretation
   contract and implementation manifest. That manifest must describe the
   actual capability and limits. Bind every material option in the raw
   immutable request bytes or in the fixed use and reader revisions.
   Do not let an input product supply these host inventories.
2. Supply separate semantic and computational feature digests. The
   dependency closure must declare the operation throughout. Unknown
   required meaning or absent installed reader prevents interpretation.
   Missing computational support prevents execution. Optional annotations
   stay available in inspection. Any annotation required for a result
   must instead be declared required. Verify dependency completeness and
   applicability independently before trust.
3. Each package, including association imports, needs a Commons Engine
   receipt. The host supplies Approval only for independently authenticated
   receipts whose standing it can establish. Omit untrusted or stale
   receipts. Retain the original engine statuses, including any withheld
   projection. A valid receipt does not settle scientific applicability.
4. Without a decision inspect the scope. The canonical scope includes
   the profile, operation, reader, target key, use, exact input digest,
   ordered package owners, document and receipt hashes, and the ordered
   contributing identities with entry and body hashes. Entry hashes
   cover the evidence map, links, declared operations and semantics.
   The final package identifies the target owner. Any change to optional
   metadata in these products requires a new scope.
5. Use the [decision shape](quantity-access.md) with profile
   `measurement/operation-access/1`. Supply the decision bytes and
   their independently trusted digest. The scientific reviewer must
   establish the exact scope and the host must check current authority,
   conflicts, intended use, expiry and withdrawals. Withhold trusted
   input when freshness is unknown. A locally calculated checksum alone
   confers no trust. A quantity-access decision cannot cross profiles.
6. On admitted active use, invoke only the verified local reader on the
   exact pinned inputs. Use historical admission only for the corresponding
   replay. Record the entire start report in trusted host state. Keep any
   result private until `finish(start, ...)` repeats the same call with
   independently refreshed host inputs. Require the same admission,
   scope, decision digest and replay instant. Discard the provisional
   result on any error or withheld outcome. The host must enforce these
   checks and prevent concurrent substitution or revocation races.
   A report is a trace and never a reusable credential.

## Failure and replay

An invalid request or trusted decision can raise DataError at entry.
During the final check a DataError withholds release and retains the
failure detail. Preserve other exceptions as errors and never release
a result after an interrupted check. A missing, denied, expired,
withdrawn or mismatched decision cannot authorize use. For an archived
replay supply independently preserved receipts, mandate and decision
valid at the same explicit UTC second, with complete historical evidence.
A later withdrawal remains in the record. Replay cannot reinstate
current use. Retain both checks, exact bytes and any relevant withdrawal
and trust history. No live registry is required. Offline checks cannot
discover an undisclosed withdrawal or determine actual issuer authority.

[Independent scenarios](../research/admission-oracle.md) specify the
[expected effects](../research/admission-oracle.psv). The [tests](../tests/test_admission.py)
use synthetic approvals and a controlled time source. For the late case
the decision is extended to 13:00 so receipt expiry at 12:00 is isolated.
A separate check exercises scientific expiry at 11:00. These development
checks cannot stand in for qualification of any individual operation.
