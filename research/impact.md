# Scientific dependencies for operations and reference measurements

Run `python -B -m research.impact ../sces` from the checkout with the
[pinned authorities](../docs/governance.md). Keep stdout bytes, the
source and environment identities and exit status. Discard partial
output on failure. Reconciliation reopens the evidence and checks
subject pins and search and challenge assignments for this run.

Start with an obligation key under `obligations`. Follow `direct` for
one step and `ancestors` for the entire dependency set. Look up each
subject's question, required evidence, challenge, record paths, review
and decision basis. Follow the basis in [decision_basis.py](decision_basis.py)
to reproduce a scoped investigation. Historical links preserve replaced
claims. Leads may include discovery material and are never automatic
branch selections. For each proposed use verify the actual conditions,
rights, limitations and applicability. Resolve open dependencies before
claiming completion. An empty list says nothing about the node's own
review or final qualification.

For example, `ref/duration` requires subtraction and conversion. Inspect
both operations and all twelve branch reviews in addition to the
scientific premises. The reference adds these branch dependencies since
the operation itself already precedes its branches. This direction avoids
an operation depending on itself. A malformed input or unavailable rule
can affect the reference even if ordinary subtraction works.

Use `affected` for the reverse question. A changed count obligation
requires revisiting the eligible count and proportion references.
The undisclosed challenge for subject 21 leaves affected operations
open until after candidate freeze. Prepare the evidence in advance.
Keep the sealed candidate unchanged and record qualification separately.

This map covers declared investigation relationships. A shared source,
implementation, interpreter, policy or fixture may affect additional
reviews. Do not use absence from this map to skip validation. Check
such dependencies separately and run the full protected gates.

## Independent reconstruction

With the ledger at d5bbfee3a277028a1e97705f98a63a1e50f33f32 the
independent reviewer used a separate stack walk from each obligation,
read references.psv, expanded each operation into six branches and
inverted the paths. All 584 rows matched, including 657 lead assignments
and 55 historical assignments. No closed row had an open prerequisite.
The baseline output SHA-256 was
`d7c58d5d6480089e6911864c849d9bff0d9520b2f6b51b3b65df734782373799`.
The 500 open obligations comprised one subject, two searches, 70
operations, 420 branches and seven references. Subject 21 affected 16
operations, their 96 branches and two searches. No reference directly
or transitively required that subject in the declared ledger.
The reviewer relied on the same prior reconciliation for decision
validity. Repeat the check after changes to the underlying obligations.
