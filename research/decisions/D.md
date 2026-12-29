# D · Changing denominators

Reuse [sampling](../discovery/sampling.md), [citation review](../discovery/sampling-citations.md),
[survey](../discovery/survey.md) and [resource](../discovery/resource.md)
screens. Apply the five linked first revisions in their own settings.
Use [02](02.md), [06](06.md), [08](08.md) and [19](19.md) for target,
aggregation, design and unresolved evidence. The [flow](../../docs/population-flow.md)
is a local reporting rule.

* Declare the opportunity grain, planned universe, selection material
  at each stage (sampling-frame), eligibility boundaries, actual
  treatment and exposure. Document repeated records and event identity.
  Noncontact can leave eligibility open (sampling-eligibility).
  Warmup exclusion (resource-warmup) illustrates a distinct rule for
  analysis, without erasing the underlying attempts or their expenditure.
* In the [example](../flow_example.py) use eight planned opportunities.
  Count seven in scope, six enrolled, five attempted, four completed,
  three successful, four valid, two accepted and one reported. Success
  includes an invalid result c. Validity includes unsuccessful d and
  incomplete e. Here acceptance requires both success and validity.
  Only a was reported. Reconcile the unreported acceptance b explicitly.
  Of the eight, a and b were accepted. The four reported **rates of
  acceptance** in the synthetic calculation are 2/8, 2/5, 2/3 and 2/4
  for planned, attempted, successful and valid opportunities. Reporting
  one accepted case alone would hide the denominators. The [tests](../../tests/test_flow.py)
  require a reason for every classification. An unresolved attempt
  prevents a definite proportion for that denominator.
* A person with three events over two days and a second with none
  over four days give 3/6 events per person-day but 1/2 persons with
  any event. Equal numbers here have different units and targets.
  Repeated events also need not be independent observations.
* Preserve base weights, nonresponse and coverage adjustments separately
  (sampling-adjust), and the measurement-specific subsample (survey-weights).
  Two units with outcomes 1,0 and weights 3,1 give a weighted share 3/4
  against the unweighted 1/2. Swapping weights gives 1/4 at unchanged
  sample size. Even identical reported shares provide no variance
  formula. Two terms with equal variance v and covariance c give variance
  (v+c)/2 for their simple average. Require the actual design, clustering,
  inclusion and uncertainty evidence. No general weighting estimator
  is invoked by the finite reader.

Stop at this reconciliation. Require independent support for declared
membership, protocols and reasons. Reopen on changed semantics,
selection or premise failure. No operation or release approval.
