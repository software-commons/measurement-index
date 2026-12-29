# Checking a linear uncertainty budget

Use the [schema](../schemas/domain/uncertainty.schema.json) and
[synthetic example](../research/uncertainty_example.py) with
`measurement.uncertainty.assess(raw, expected_digest, model_bytes, system_bytes, decisions=...)`.
This development reader checks one output at a time. The model digest
binds the [deviation map](covariance.md) and its unit system. The budget
digest covers the entire canonical document. Read the result with both.

Each named input has an estimate in its stated model unit. Document the
basis of that estimate, distribution, degrees of freedom or reason they
do not apply, calibration, correction and remaining effects by immutable
reference. Use A for statistical evaluation of repeated observations,
B for other evaluation, mixed for a documented combination. This tag
classifies the route of evaluation. It cannot establish independence or
separate random from systematic effects. A shared correction may affect
several coordinates. Supply its cross terms and count its variance once.
Require the full joint law or a justified account of dependence and any
unknown distributional detail sufficient for the requested use.

In the output difference unit, supply the nonnegative combined standard
uncertainty u. The reader checks u² against the output diagonal computed
from all inputs. Null withholds this check, including for an irrational
root with no exact rational representation. Retain the variance in the
model result. Never silently round it. Optional expansion requires a
factor k greater than one, U = k u, and its own justification. A separate
optional coverage interval gives closed endpoints in output coordinates,
a probability in (0,1] and a basis explaining the output estimate,
distribution, conditioning and endpoint construction. It can be
asymmetric. Neither expansion nor interval implies the other. Report a
confidence procedure separately with sampling design and repeated-use
interpretation. Scope is marginal for one coordinate. Simultaneous regions,
approximation tolerances and specialist methods require separate profiles.

Use the returned binding keys to look up independently verified decisions
for the exact budget digest, role path and reference. The host must check
the measurand, conditions, assumptions, distributional evidence, model
adequacy, limitations, all input roles and any interval or factor claims.
A justified inapplicability requires a reviewed record. A null reference
or absent decision remains unresolved. No self-asserted authority travels
in the budget. Unsupported interpretation takes precedence over an
exclusion, then insufficient evidence for unresolved or conflicting
premises, missing matrix entries or absent u. Preserve every disposition
and gap. Only complete supported requests are conditionally applicable.
The arithmetic flags alone never establish coverage. Invalid structure,
conflicting pins or inconsistent arithmetic fail validation. Unfamiliar
profiles and exhausted numerical limits stop as unsupported. Propagation
uses its own bounded call followed by at most two bounded multiplications.
