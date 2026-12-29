# Replaying an added analysis

Use `measurement.reanalysis.compare(previous, current, decisions=...)`.
Each bundle contains [analysis bytes](../schemas/domain/reanalysis.schema.json),
the independently expected canonical digest of those bytes, the exact
[quantity method](quantity-methods.md) bytes and the unit system bytes,
in that order. All digests use canonical Commons Engine encoding. Retain
both bundles, original source records and implementations with the
historical decision. See the [synthetic fixture](../research/reanalysis_example.py).

## Record and replay

Supply an owner-qualified analysis ID and positive revision. The analyses
must have distinct identities. Both need a purpose and an activity.
Use initial for a first calculation, additional for another question,
and recalculation for computing a prior target again. Activity describes
the study record, independently of this reader replaying both calculations.
Purpose names a host-resolved meaning, including exploratory use. Changing
purpose or any record byte affecting canonical content requires a fresh
pin. The host checks the revision history and intended relationship.

Each parameter name binds a typed method input to a source reference.
For observations include collection time when known. An externally
specified parameter uses a null collection time. Verify extraction,
instrument, actual observation identity and role against the original
sources. Identify each atomic reading separately, including identity in
its content. Multiple arguments can reference one identical reading.
One source revision cannot give different values, roles or times.
One record uses at most one revision per observation ID. Reusing a
digest under distinct source revisions is ambiguous in this profile.
The host must check aliases beyond digest equality. Review references
and source pins share a namespace. Resolve every external reference
to an exact owner, edition, target and digest outside the data.

The method pin verifies its canonical definition. The method itself
pins the system. Rebuild the input map from all rows, derive the typed
result and check its complete report digest against calculation. Output
identity hashes an object with analysis equal to the ID, revision and
record digest reference, and result equal to that replay report.
The ordered pair digest hashes previous and current output identities.
A reproduced value alone cannot verify an old method, observation or
output. Preserve failed checks and investigate mismatches. No record
is overwritten. Use compatible archived readers for historical replay.
This profile handles two supported methods with a common reader contract.

## Chronology

Use UTC whole seconds in YYYY-MM-DDTHH:MM:SSZ form. Give registration of
the plan revision, actual selection of the analysis, first relevant
evidence access by its decision makers, inclusive observation cutoff
and computation. The computation time is mandatory. For other unknown
times use null. Reject events after computation, observations after a
known cutoff or computation, and reversed analysis order. Registration
and selection are each compared with access. A tie at available precision
or missing comparison time gives unknown. Earlier registration alone
cannot establish prespecification of an analysis chosen after access.
Require actual plan coverage and evidence of the access boundary,
including prior exposure to the same data. The host must exclude any
attempt to reset an access date for a new use by an informed analyst.

For each current observational input report exact reuse, changed revision
of an earlier source ID, or timing of a previously unlisted ID relative
to the previous computation. A later collection needs strictly later
time. A prior unlisted reading is not fresh evidence. A revised record
is not automatically a new measurement. The reported inputs_changed
compares the numerical method input documents. It does not detect source
changes at equal values. Inspect observations separately. Formula change
compares complete method document digests, including rules. Method change
compares versioned references. No change implies statistical independence.

## Interpretation

Use an empty decision table to inspect the calculations and recover
binding keys. Bind every external decision to the pair digest, side/role
and reference with [the proxy binding](../measurement/proxy.py).
Review both plans and timing records, assumptions, full comparison
families, selection correction or exploratory limits, common evidence
and dependence, observation provenance and extraction, implementation
and method authority. Verify handling of all actual and possible
analyses relevant to the claim. Assertions inside the documents cannot
authorize themselves.

A host exclusion yields incompatible. Otherwise an unsupported premise
blocks interpretation. Missing or conflicting support, unknown timing,
uncertain collection classification or a nonnumeric gap in either
calculation withholds the conditional finding. Check the outer status
before using any diagnostic. Even a conditional result establishes
neither comparability of outcomes, independent replication, current
authorization nor the validity of a selected conclusion. No general
investigation of clock accuracy or estimator execution is included.
