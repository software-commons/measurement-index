# Different operations on a root and its prerequisites

A downstream owner can define an operation using a shared definition
without asking its publisher to implement or even name that operation.
Use the [product format](product.md) unchanged. The original [single
operation contract](operation-admission.md) still requires the same
operation on every contributing record. This separate optional contract
requires the exact operations of each record. Never fall back from an
unsupported operation to inspection.

## Offline plan

The downstream method owner supplies an immutable [plan](../schemas/domain/dependency-operations.schema.json).
The host validates the method, exact roles, argument flow, link completeness,
scope and intended use independently. Install its expected raw SHA-256
outside the request. No registry or online service is involved.

- Set profile to `measurement/dependency-operations/1`. Address each
  record by joining the exact knowledge document SHA-256, a slash and
  the 32-hex record ID. The document binds the edition, entry and body.
  The host must also verify the archive bytes and owner mandate.
- Set root to the requested record in the last supplied package. Map
  its address in calls to a list containing just the requested operation.
- Map every transitive prerequisite to a nonempty list of the operations
  actually needed from that record. Every operation must be declared on
  its target. Sort distinct names in Unicode code point order. Limit each
  name to 1024 UTF-8 bytes and the sum of list lengths to 4096. Omission,
  unrelated targets, duplicates, cycles and substitution are invalid.
  Association-only targets cannot satisfy a prerequisite.
- A shared node gets the union of the required operations across all
  paths. This set supplies no execution order or argument wiring. Bind the
  call sites, multiplicities, parameters and data flow in the reviewed
  reader manifest or the immutable request. Refuse unresolved requirements.
  For example, inspection can supply the meaning of a duration to an
  independently installed range reader. It cannot perform time conversion.
  A prerequisite that must compute requires its actual declared operation.

## Using the host adapter

Call `measurement.dependency_operations.inspect(inputs, key, operation,
plan=raw_plan, expected=plan_digest, semantics=meanings, computations=kernels)`.
Supply inputs in the original product order. Pin the schema and reading rule
of every contributing record as well as the required semantic features for
each named operation. Keep computation pins separate. A missing declaration
or required meaning takes precedence over unavailable computation. Return
all gaps. Inspection never releases a result.

For a governed operation call `admit` in the same module with those arguments,
the raw immutable request as fourth positional argument and the extra
keywords use, installed, decision, trusted and optional replay_at. Key the
host's installed mapping by the pair (address, operation). Values identify
the independently installed implementation and interpretation manifest by
ID, revision and SHA-256. Missing readers prevent interpretation. Nothing
is loaded from publisher-controlled instructions.

Apply the original receipt, scientific decision and time checks, including
receipts for associated packages. Use this profile ID for the decision.
The canonical scope binds the plan hash, use, operation, root key, request
hash, ordered package identities and receipts, plus every contributing
address, owner, entry digest, body digest and selected reader. A decision
from the earlier profile cannot authorize this scope. Verify the independent
decision bytes and digest through protected custody. New inputs, plans or
readers require a fresh decision for that scope.

Only an active admission permits the specified current use. Check
`finish(start, ...)` with fresh host inputs before releasing a result.
Withhold on refusal, validation error, changed scope, lost authority or
expiry. Historical decisions support historical replay only. A missing
Commons receipt prevents Commons admission. Owners using their own
scientific governance can inspect and assess their records independently
without claiming Commons approval.

## Development evidence

The [synthetic owner](../research/dependency_example.py) names a new
range operation and depends on the duration definition in candidate 3.
Its exact plan contains 18 inspection prerequisites and one owner operation.
The original same-name call refuses interpretation. The separate plan
recognizes the fixture capabilities. The lack of receipts prevents use.
The [archive test](../tests/test_foundation.py) checks the unchanged
upstream digest. [Separate synthetic grants](../tests/test_dependency_operations.py)
exercise multiple requirements, authority changes and historical time.
No actual range result, publication or post-seal test follows from these checks.
