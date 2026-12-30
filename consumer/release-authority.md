# Checking release authority offline

The [host helper](release_authority.py) sits outside the data ZIP and
reader library. Obtain the helper from the reviewed source and authenticate
the actual installation before importing anything. Never load code or
trust settings from a data package. The helper consumes host decisions.
It cannot issue a receipt, establish who may approve a release, resolve
conflicts or discover an undisclosed withdrawal.

## Inspect the binding

Use the [distribution and external event record](../research/release/distribution.md)
from the same verified run. Preserve the original bytes. Before activation,
compare them to the independent review and event evidence. After release,
obtain both pins through the authenticated release decision. The following
host-side command only checks the first-edition inputs. Supply the exact
SCES report digest and adopted SCES policy bundle digest.

```sh
python -B -m consumer.release_authority "$DIR" "$DIST" "$PROOF" "$S" "$C" "$REPORT" "$POLICY"
```

Require the release inputs and host hashes to agree with the independent
record. The command never processes a receipt. It does not replace the
build, provenance, materials, eligibility, scientific or installation
checks. For application use, call inspect_release with immutable ZIP and
event bytes and separate distribution_pin and event_pin arguments.
Preserve the resulting release map unchanged inside the trusted host.

## At each refresh

1. Require a fresh authenticated release-list assessment for the intended
   owner, dataset, edition, operation scope, installation and mode.
   Resolve withdrawals and conflicts or withhold. Independently authenticate
   the [common receipt](https://github.com/software-commons/.github/blob/efaa64cf272f219f03ea78433f0db3d05182d8a3/knowledge/v1/receipt.schema.json)
   and the exact independent review bytes. Verify the report, policy,
   deployment and trust chain under the adopted governance rules. Do not
   accept a list supplied by the measurement, caller or archive.
2. Supply the following separately verified raw evidence in the host's
   evidence map. The domain record covers the authorized scientific and
   operational assessment. The adapter record identifies the verified
   implementation. The build record describes the actual build inputs
   and environment. The dependencies record binds the complete dependency
   closure. The interpretation record binds the adopted interpretation
   policy. The installation record must cover the observed library,
   host modules, loaded paths, interpreter, dependencies and capabilities.
   Check each record against reality independently. No byte digest can
   perform that assessment.
3. Use the scope digest from the authorized release decision. Its format
   is the digest of Commons Engine canonical encoding of the release map
   under release and six raw SHA-256 values under evidence with keys
   domain, adapter, build, dependencies, interpretation and installation.
   The local scope function reconstructs the comparison value only.
   The approved scope cannot be learned from this local computation.
4. Project the authenticated decision to a tuple containing exactly one
   mapping. Fields are status (approved), receipt and review (independent
   raw SHA-256 values), scope, from and until (UTC seconds), and replay_at
   (null for current use). Missing authority yields an empty tuple. Never
   select a convenient entry from conflicting candidates. A historical
   replay needs independently established standing at its exact instant.
   Retain the original list, decision, validity and withdrawal history.
   This local projection leaves the common receipt schema unchanged.
5. Call admit with the release map, raw receipt, evidence, review bytes,
   trusted tuple and optional replay_at. Commons Engine checks the raw pin,
   version and interval. The host also compares the document, evidence
   inventory, edition, dataset, SCES policy and report, and review digest.
   Both intervals are half open. The returned Engine Approval checks both
   intervals on use. Never cache that object across refreshes.
6. Under one stable read boundary, verify the actual foundation ZIP against
   release["foundation"] and use Engine.open_product with its document pin
   and approval, or supply the checked approval to the authenticated
   Measurement product input. Apply the [recorded-use guard](../docs/recorded-use.md)
   or [operation-specific review](../docs/operation-admission.md). Refresh
   independently before release of a result. If trust disappears withhold
   approval. On any error withhold the result and preserve the diagnostic.
   Historical results retain historical status. Preserve original request,
   response, checks and all external inputs. Never substitute operation
   eligibility or evidence applicability with release approval.

## Development evidence

The [independent oracle](../research/release/receipt-oracle.md) predates
the implementation. The [tests](../tests/test_release_authority.py)
use a separate artificial document, simulated trust and controlled clock.
They include repinned receipt substitutions, changed attachments, expiry,
changed installation and loss of authority before delivery. The retained
[development distribution](../research/release/distribution.md) produced
release inputs digest
74eec0611123cedec7124bc6b49043b4317646c7da973e13373ec17be2761965
with the later host and no approval. No actual selected edition has
been approved or qualified for use by these exercises.
