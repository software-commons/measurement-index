# Applicability of a statistical analysis

[Assess](../measurement/inference.py) one [analysis record](../schemas/domain/inference.schema.json)
against one specified plan. Use Commons Engine canonical JSON and an
externally expected request digest. Resolve the plan from the authorized
source separately from what was reported. Never manufacture the required
fields by copying those used. The [example](../research/inference_example.py)
contains synthetic pins. Its matching records without decisions confer no support.

## The plan and the reported design

The analysis pin identifies the exact reported work, inputs, result
and provenance. For both required and used records pin each field by
qualified identity, revision and digest. Bind the following content.

* Population, frame, selection and eligibility specify the target,
  sampling stages, inclusion probabilities, restrictions, noncoverage
  and nonresponse. Preserve unresolved eligibility.
* Strata and clusters identify memberships, hierarchy and matching.
  Distinguish sampling, assignment, observation and inference units.
  Describe dependence including shared histories, repeated attempts
  and sampling without replacement. Record a reasoned inapplicability
  record where appropriate, including designs with no assignment.
* Weights identify the population and exact analysis subsample,
  probability basis, adjustments and any calibration. Variance identifies
  the joint design, variance components, estimator, reference variance,
  degrees of freedom and treatment of singleton strata. No independent
  variance default for weighted observations.
* Estimand states the quantity of interest including contrast, time,
  conditioning and treatment of unobserved outcomes. Estimator describes
  the rule and any finite sample or model corrections. Specify population
  parameters separately from observed statistics.
* Family lists every comparison and endpoint considered. Multiplicity
  describes the controlled risk, scope and adjustment. Selection-time
  binds the plan chronology, deviations and exploratory selection history.
  Interval references the confidence, credible or prediction target, test,
  sidedness, calibration, margins, error risks and construction as applicable.
  Assumptions include model, diagnostics, identifying restrictions and
  sensitivities. Use the [specialist descriptor](specialist.md) when
  a procedure needs external execution.

## Independent premises

Require distinct claims for frame coverage, inclusion probabilities,
missingness, independence or modeled dependence, weight adjustment,
identification, precision, method validity, selection adjustment and
robustness. A shared study is still one source. The host evaluates each
claim, including all inapplicability reasons and the authority to use
the analysis. Inspect with an empty decision dictionary to obtain keys.
Each key is the canonical digest of an object with scope equal to the
request digest, premise equal to inference/ followed by its role and
claim equal to its pin. Retain decision snapshots for replay. An absent
claim has a missing reason and cannot be supported by a host key.

Malformed data raises DataError and unknown profiles raise
UnsupportedOperation. Unsupported decisions take precedence, then
exact plan mismatches or exclusions, then gaps or conflicts. The
respective statuses are unsupported-interpretation, incompatible
and insufficient-evidence. Retain every discrepancy. Missing used
records require explicit reasons. Matching records with all supported
claims give conditionally-applicable only. New analysis plans require
new bindings. An honestly relabeled exploratory analysis can be assessed
under its own rules without retrospectively becoming prespecified.
No test, weighting adjustment, confidence statement or conclusion is
computed here. See the [worked challenges](../tests/test_inference.py).
