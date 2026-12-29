# Adjudicating the 30 scalar location differences

**Candidate decision.** Adopt [two distinct locations](../docs/scalar-diagnostics.md)
for the two static checks at issue. Retain the original predictions and
the exact legacy reader response. This is an interpretation convention.
It leaves the reader, schema, evidence and protected decisions unchanged.

The [original reviewer](scalar-static-review.md) identified the field
to inspect. The reader code at the studied revision identifies the
operator rejecting its arguments or the payload it cannot interpret.
In all 15 arity cases the reported path resolves to the parent of
the predicted list. In all 15 unfamiliar-type cases the two locations
are siblings. These differences do not change the error category,
whether evaluation proceeded, or the absence of a numerical answer.
They do affect a consumer highlighting an editable field. Consumers
must not silently substitute either pointer for the other.

Run `python -B -m research.diagnostic_review` with the pinned engine.
Compare the complete 83,675-byte report with SHA-256
`008bee7ba2e1315e84b6954d26eb72faa062bc381d7f010d9a7f0b243d8631ee`.
The historical table binds the original row hashes, predicted and
observed paths and a case key. The 180 synthetic calls cover empty and
excess lists and two payloads under the same unfamiliar type, each at
three placements for 15 operators. Thirty reproduce the original inputs.
The report never promotes a developer answer to an independent prediction.

The [separate check](diagnostics-independent.md) at
`46de9a0c5f229c45d74f7615546122dc07117daf` used the schema for arities,
the convention for locations and source code for exact wording.
Replaying its 246 calls reproduced 45 accepted programs and 201 static
rejections. It also tested contradictory errors, valid neighbors and
names with spaces, colon, slash and tilde. The convention now explicitly
states the earlier-check and schema limitations observed in that review.
These overlapping runs do not measure independent statistical samples.
No claim is made about arbitrary invalid requests, automatic repair,
source truth, or authority to publish an operation.
