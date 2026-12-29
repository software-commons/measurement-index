# Exact adherence to a sequence of exposures

Check the [request](../schemas/domain/protocol.schema.json) with
`measurement.protocol.assess(raw, expected_digest, decisions=...)`.
The [synthetic example](../research/protocol_example.py) contains a
balanced pair of treatment sequences. The procedure checks one
complete, strictly ordered design. Concurrent, adaptive or partially
ordered protocols need their own interpretation. Never impose a
chronology by sorting an archive.

Pin the canonical request and nested plan separately. The host verifies
the registered plan identity and date against independent records before
supporting its assignment and deviation rules. The nested digest alone
does not establish that the plan preceded data collection. Rebind the
whole request for any change. Each reviewed premise binds the request
digest, role path and immutable evidence reference via proxy.binding.
Null or absent support cannot justify use. Supply explicit reviewed
reasons for inapplicability.

* The plan identifies the question, population, eligibility, exclusions,
  unit and arm allocation, randomization mechanism, blocks, blinding,
  response acquisition and scoring, analysis, deviations, diagnostics
  and confirmation design. Preserve all factor levels, aliases and
  interactions in the analysis. Stage keys identify scheduled exposures.
  Conditions pin local identifiers for workload, apparatus, controls
  and environment through the assignment record.
* Actual records document the complete inventory, enrollment, allocation,
  masking, chronology, learning, carryover, confounding, dependence,
  deviations, selection, estimability and confirmation. Record absent
  planned stages as missing. Document any excluded subjects and outcomes
  even when a separately planned analysis can omit them. One source
  pin identifies one event. Its verification covers its stage mapping
  and actual factors. Allocation verifies common coding across the plan
  and observed data. Inventory warrants membership and linkage. Chronology
  independently warrants the ordered stage keys and period meanings.
* Every exposure identifies its assignment unit, period, treatment, block
  and conditions. Record repeated units explicitly. A null actual factor
  is a gap. Use [matching](matched.md) for detailed role partitions,
  [history](history.md) for inherited state and [replication](replication.md)
  for a separate independent-study claim. The profiles have separate
  identities. Require crosswalks and source checks before combining them.

A deviation is decisive only under supported planned assignment, exact
deviation policy and observed inventory. A changed relative order of
common keys additionally needs chronology, an extra key its event source,
and changed factors their event source and actual allocation. Block and
period discrepancies also need the blocking or chronology record
respectively. Each issue lists its own premises. An independently
established exclusion or decisive issue excludes exact adherence.
Otherwise unsupported interpretation precedes insufficient evidence
for missing stages, missing factors, unresolved or conflicting warrants.
Only full support gives conditional applicability. A different analysis
may admit deviations under separate rules. Preserve the exact comparison.

Both sequences are bounded at 4096 stages. Duplicate stage keys or
reused source identities are malformed. Unknown profiles or exceeded
limits are unsupported. Output unit and treatment groupings are
descriptive, including on refusal. They neither qualify independent
replications nor estimate period effects.
