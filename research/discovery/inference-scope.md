# Inference assumptions and lead reconciliation

[Design discovery](design.md), [survey guidance](survey.md), [sampling](sampling.md),
[UN citations](sampling-citations.md), [missingness](limits.md),
[primary methods](inference.md) and [sensitivity](sensitivity.md)
address different questions. For handbook and original estimator citation
passes use [distribution](distribution.md) and [summary review](summary-pass.md).
Search windows retain their other uses. No design, prior, weighting scheme
or numerical inference method is selected by this pass.

## Family P

Reopened [chapter 5](https://www.nationalacademies.org/read/12955/chapter/7)
in the 2010 National Research Council report on 2026-12-29 07:05 UTC.
Backward to the Rotnitzky et al. (1998) example and Scharfstein and Robins
(2002) on sensitivity to censoring assumptions. Retain as leads if estimating
those models. No implementation or result from either study is required for
the chapter's robustness concept. The chapter 4 lead in the initial search
is superseded for precise assumptions by the independent direct Seaman
readings. Do not equate a possible sensitivity analysis with identification.

Forward via English web reader, same cutoff, results in order.

`"The Prevention and Treatment of Missing Data in Clinical Trials" sensitivity analysis NRC panel recommendations site:pmc.ncbi.nlm.nih.gov`

1. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC3771340/) — Full text inaccessible
2. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC4631258/) — Full text inaccessible
3. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC3393113/) — Full text inaccessible
4. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC5944851/) — Full text inaccessible
5. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC6916420/) — Full text inaccessible
6. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC3287776/) — Full text inaccessible
7. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC7572524/) — Application outside question
8. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC8483948/) — Domain recommendations outside scope
9. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC8789297/) — Citing review, reference 7 verified
10. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC4203602/) — Full text inaccessible
11. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC6916420/pdf/#page=1) — Same application
12. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC13774960/) — Domain-specific recommendations
13. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC11669851/) — Full text inaccessible

Return 9 cites the 2010 report in reference 7. A similarly named
2012 journal paper is distinct. The citation gives no authority to
extrapolate the reviewed procedures. No material change to the original
attributions follows. See the original publisher correction search.

## Disposition of additional leads by window rank

* Nonresponse 1, 3, 5, 14. Necessity, completeness and subset-specific
  results could change a converse. Use only the sufficient statements
  with their stated parameter and pattern scopes. Do not rely on
  textbook editions or infer a universal necessity.
* Causal 2, 5, 14. Different targets and joint assumptions are precisely
  why the target and identification argument must be pinned. No comparison
  of estimators or substitution of model assumptions for assignment design.
* Prior 1, 3, 19. Alternative perturbations and local sensitivity need
  separate diagnostics. Restrict the example to the named power changes.
  Set identification leads 2, 5 and 9 supply no point estimates. No use
  or count of these versions as independent studies.
* Equivalence 3, 4, 8, 10, 16, 20. Retain alternatives for specialized
  test selection only. Require a declared family and joint error control
  for multiple inferences even if each component is a two-sided interval.
  No transfer of one test's calibration to another design.
* Power 1, 4, 6, 7, 9, 11, 15, 19. Uncertain correlations and unequal
  clusters preclude adopting a universal design effect. No planning
  constant, formula or simulation from the metadata is used. Require
  sensitivity to the actual design and size distribution.
* Repeated measurements and incomplete blocks. No blocked estimator,
  rank test or model of within-unit covariance is chosen. Retain
  the separate full design investigation. The handbook variance
  example's null labels and Diamond calculation remain excluded.
  Detectability is conditional on the alternative and error risks.
  No variance test or sample-size calculation is approved here.

These limits address question 08 only. The actual application must
reopen the relevant method literature when specifying such procedures.
