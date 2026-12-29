# Transferring a measurement interpretation

The [contract](../schemas/domain/transfer.schema.json) describes one
directional argument. Use [assess](../measurement/transfer.py) on Commons
Engine JSON with a separately pinned canonical digest and external decision
map. The [example](../research/transfer_example.py) uses synthetic pins.

Pin both endpoints by owner-qualified identity, revision and digest for
instrument, administration and scoring method, language, population,
context and selection. Pin construct, purpose, estimand, model, link,
anchors, uncertainty and limitations of the proposal separately.

| Premise | Required assessment for this use |
| --- | --- |
| construct-alignment | Meaning and coverage in both settings |
| adaptation | Language, scoring, mode and administration changes |
| parameter-restrictions | Which equality constraints are needed, supported or relaxed under this model |
| matching | Adequacy of the conditioning variable and common metric, including circularity |
| item-functioning | Conditional response differences and nuisance explanations |
| test-functioning | Effect on the whole score or target, including cancellations |
| selection | Enrollment, nonresponse and adjustment assumptions |
| overlap | Target support, gaps and justification of any extrapolation |
| link-validation | Direction, stable anchors, range, validation design and link error |
| precision | Sensitivity, power, uncertainty and what a negative finding can exclude |
| contrary-evidence | Alternative explanations and resolution of discrepancies |
| applicability | Exact settings, use, limits and validity period |

Use an explicit, reviewed inapplicability rationale for concepts such
as items on an unitemized measure. An absent premise takes a missing
reason. Each role needs a distinct claim. Common sources remain dependent.
A [specialist description](specialist.md) cannot execute a link algorithm.

Call with empty decisions to obtain bindings. Each is the digest of the
canonical object with scope equal to the complete request digest, premise
equal to transfer/ followed by the role and claim equal to the exact pin.
An absent claim has no binding. Resolve eligibility and permissions
independently and preserve the decision snapshot. The reader cannot
authenticate a caller or judge study quality.

Malformed requests raise DataError and unknown profiles raise
UnsupportedOperation. An unsupported decision yields unsupported-interpretation.
Otherwise an excluded premise yields excluded for this argument only.
Unresolved or conflicting decisions yield insufficient-evidence. Omitted
decisions remain unresolved. Full support yields conditionally-applicable.
Keep all diagnostics. No score conversion or causal effect follows.

The changed list compares endpoint pins only. Reversing distinct endpoints
or changing a proposal invalidates all bindings. Identical pins supply
no evidence. Never infer transitivity of links. A transfer can inform a
new [proxy argument](proxy.md) but cannot bypass its exact scope test.
