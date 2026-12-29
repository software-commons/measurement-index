# Finite sample summaries

See the [dated chapter and citation follow-up](summary-pass.md).

## Statistic

On 2026-12-29 at 01:08:12 UTC the web query `site:itl.nist.gov handbook percentiles outliers distributions estimators` returned these 18 entries. Metadata triage only.

1. [7.2.6.2. Percentiles](https://itl.nist.gov/div898/handbook/prc/section2/prc262.htm) — Retain percentile conventions
2. [7.2.6.2. Percentiles](https://www.itl.nist.gov/div898/handbook/prc/section2/prc262.htm) — Same handbook section
3. [7.1.6. What are outliers in the data?](https://itl.nist.gov/div898/handbook/prc/section1/prc16.htm) — Outlier and exclusion lead
4. [7. Product and Process Comparisons](https://www.itl.nist.gov/div898/handbook/toolaids/pff/prc.pdf#page=55) — Chapter cross-check
5. [1. Exploratory Data Analysis](https://www.itl.nist.gov/div898/handbook/toolaids/pff/E-Handbook.pdf#page=2042) — Full handbook lead
6. [7. Product and Process Comparisons](https://www.itl.nist.gov/div898/handbook//toolaids/pff/prc.pdf#page=55) — Duplicate chapter
7. [1. Exploratory Data Analysis](https://www.itl.nist.gov/div898/handbook/toolaids/pff/E-Handbook.pdf#page=2001) — Same handbook
8. [1.3.5.17. Detection of Outliers](https://itl.nist.gov/div898/handbook/eda/section3/eda35h.htm) — Outlier testing lead
9. [1. Exploratory Data Analysis](https://www.itl.nist.gov/div898/handbook/toolaids/pff/eda.pdf#page=157) — EDA chapter
10. [1.3.5.17. Detection of Outliers](https://www.itl.nist.gov/div898/handbook/eda/section3/eda35h.htm) — Duplicate detection section
11. [Glossary](https://www.itl.nist.gov/div898/handbook/glossary.htm?trk=article-ssr-frontend-pulse_little-text-block) — Terminology index
12. [1.2.5.4. Consequences Related to Distributional Assumptions](https://itl.nist.gov/div898/handbook/eda/section2/eda254.htm) — Distribution assumptions
13. [7. Product and Process Comparisons](https://www.itl.nist.gov/div898/handbook/toolaids/pff/prc.pdf#page=54) — Chapter context
14. [7.2.6.1. Approximate intervals that contain most of the population values](https://www.itl.nist.gov/div898/handbook/prc/section2/prc261.htm) — Tolerance interval distinction
15. [1.3.3.24. Quantile-Quantile Plot](https://itl.nist.gov/div898/handbook/eda/section3/eda33o.htm) — Plotting positions
16. [1.3.6.5. Estimating the Parameters of a Distribution](https://www.itl.nist.gov/div898/handbook/eda/section3/eda365.htm) — Parameter estimation
17. [Glossary](https://itl.nist.gov/div898/handbook/glossary.htm) — Glossary duplicate
18. [7.2.6. What intervals contain a fixed percentage of the population values?](https://www.itl.nist.gov/div898/handbook/prc/section2/prc26.htm) — Coverage versus percentiles

## Quantile

The web reader could not access the [OpenAlex query](https://api.openalex.org/works?search=sample%20quantiles%20statistical%20packages%20Hyndman%20Fan&filter=to_publication_date:2026-12-28&per_page=20&select=id,doi,title,publication_date,open_access). The public API returned this first window at 01:08:40 UTC on 2026-12-29 for `sample quantiles statistical packages Hyndman Fan`, through 2026-12-28. Provisional triage for the finite univariate calculations follows in rank order.

1. [W1993696170](https://openalex.org/W1993696170), 2011-11-30 — Rank convention lead
2. [W7240256541](https://openalex.org/W7240256541), 2026-11-27 — Visualization only
3. [W2046370755](https://openalex.org/W2046370755), 2014-01-01 — Competing estimator criteria
4. [W4403573327](https://openalex.org/W4403573327), 2024-10-14 — Inference beyond finite summary
5. [W7172497445](https://openalex.org/W7172497445), 2026-08-05 — Convention stress tests
6. [W2147684782](https://openalex.org/W2147684782), 2011-10-11 — Multivariate extension lead
7. [W7240253338](https://openalex.org/W7240253338), 2026-11-27 — Visualization only
8. [W4212999965](https://openalex.org/W4212999965), 2022-02-22 — Post-stratification
9. [W7252699307](https://openalex.org/W7252699307), 2026-12-17 — Compare estimator choice
10. [W4405338897](https://openalex.org/W4405338897), 2024-12-12 — Model validation application
11. [W7214385116](https://openalex.org/W7214385116), 2026-09-25 — Methods survey lead
12. [W2730560030](https://openalex.org/W2730560030), 2017-01-01 — Regression outside scope
13. [W4323570549](https://openalex.org/W4323570549), 2023-03-06 — QQ plotting lead
14. [W1753678480](https://openalex.org/W1753678480), 2016-01-01 — Confidence interval lead
15. [W4293825466](https://openalex.org/W4293825466), 2022-08-29 — Alternative dispersion
16. [W2978345901](https://openalex.org/W2978345901), 2019-10-05 — Forecast application
17. [W4403385502](https://openalex.org/W4403385502), 2024-10-14 — Software lead only
18. [W4308016146](https://openalex.org/W4308016146), 2022-11-01 — Forecast assessment
19. [W2787366533](https://openalex.org/W2787366533), 2018-02-02 — Bayesian inference
20. [W1519743882](https://openalex.org/W1519743882), 2014-01-01 — Regression outside scope

## Controlling definitions and limitations

The direct author query `Hyndman Fan sample quantiles errata author PDF site:robjhyndman.com` located the [article](https://robjhyndman.com/papers/sample_quantiles.pdf) and [author errata](https://robjhyndman.com/publications/quantiles/). The web text interleaves columns. Use the pinned scan and visual column order for equation (1), P6 and Definitions 1, 2 and 7. The corrections include frequency and symmetry statements, especially for ties. Do not reuse property counts as evidence for a preferred method. Keep repeated values, distinguish observation identity and test exact jumps. The paper's interior formulas do not by themselves qualify an endpoint convention or a choice of estimator for another population. Retain competing estimators for the selection review. Neither search is closed.
