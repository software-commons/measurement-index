# Reviewed offline quantity use

[Adapter](../measurement/quantity_access.py) · [Synthetic checks](../tests/test_quantity_access.py)

This development path answers a narrow question. May a specific consumer
apply one reviewed [quantity method](quantity-methods.md) to these input
bytes under a named use? It returns the underlying conditional calculation
only after checking a host decision and Commons Engine receipts. Input truth,
method validity, suitability for a comparison and authority to publish are
separate decisions.

## Contract

Call `reviewed_derive(inputs, key, raw, use=..., reader=..., semantics=...,
computations=..., decision=..., trusted=..., replay_at=...)`.

- Supply [product inputs](product.md), an exact formula record ID in the
  final package and immutable argument bytes. The installed adapter accepts
  a formula with one required basis edge to one unit system. Additional
  basis links are ambiguous. The method must pin the actual unit system.
  Other operation graphs require their own supported interpretation.
- The host authenticates the ordered owner and namespace mandates,
  distribution bytes, installed reader identity and understanding of
  the feature pins. Supply reader as a qualified ID, positive revision
  and SHA-256 object, and use as an exact host-defined context ID.
  Use a new identity after a material change to the context. The host
  supplies Commons Engine Approval objects from independently trusted
  receipt digests. All imported packages, including association imports,
  require receipts in this distribution policy. Scientific lookup status
  checks concern the two contributing records. No claim about the
  scientific standing of incidental associations follows.
- With no operation decision, inspect the scope and withhold the calculation.
  Its digest covers Commons Engine canonical JSON. The scope binds the
  profile and operation, intended use, installed reader, ordered owners,
  document and receipt digests, target IDs and packages, method and unit
  system digests, evidence pins by expression path and exact argument bytes.
  Equivalent formatting of those arguments needs a new digest.
- A qualified host must verify the referenced scientific review and
  provenance, control scope, evidence dispositions, dependency closure,
  applicability, trust period and withdrawal history outside this function.
  It supplies a separate decision document as bytes and the independently
  authenticated SHA-256 of those bytes. Never infer trust by hashing a
  document supplied by a package. A matching digest alone cannot reveal
  that a newer withdrawal exists. Remove the previous grant immediately
  upon withdrawal. Withhold current trust when freshness is uncertain.
  This reader cannot authenticate an issuer or establish the truth of a
  review reference. The test-only issuers confer no publication authority.

The decision has exactly six fields. Use profile `measurement/quantity-access/1`,
scope equal to the returned scope digest, decision equal to approved, denied
or withdrawn, review as an exact ID, revision and SHA-256 reference, and
from and until as UTC instants at whole seconds ending in Z. The interval
includes the start and excludes the end. A malformed trusted decision raises
a data error. A missing, untrusted, denied, withdrawn, mismatched or expired
decision withholds calculation. Unsupported semantics and unavailable
computation have distinct outcomes. A withheld common lookup retains the
original lookup result even when no projected record is available.

## Replay and interpretation

Current use requires current receipts. For replay, supply the preserved
decision and matching receipts for one explicit historical UTC second.
Each package must use that exact instant. The decision scope is stable
across replay of the same inputs. The result mode and admission distinguish
historical use. Recheck both receipts and decision validity before returning
the value. A validity failure must discard any computed result. Historical
outputs cannot support current admission.

Trace the original lookup envelopes through inspection, then the separate
scope and issues. Successful evaluation preserves the quantity reader's
conditional authority, gap trace and conversions unchanged. A valid decision
cannot force a defined value, authorize a different method or permit reuse
for another purpose. Direct calls to the arithmetic reader remain conditional
and carry no admission result.
