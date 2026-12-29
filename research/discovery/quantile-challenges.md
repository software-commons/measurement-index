# Quantile selection and challenge record

Follow-up on 2026-12-29 UTC to [the finite summary review](summary-pass.md).
Given a complete finite frame, which order
calculation answers an explicitly stated descriptive question? No training,
sampling, calibration or inference is assumed.

## Outstanding discovery leads

The web reader could not resolve five individual OpenAlex work URLs.
At 04:57:34 UTC the [public metadata query](https://api.openalex.org/works?filter=openalex_id:W1993696170%7CW2046370755%7CW7172497445%7CW7252699307%7CW7214385116&select=id,title,doi,open_access,publication_date)
recovered the titles and persistent identifiers. Searched the web for each
quoted title, appending `quantile ranks` for 1, `definitions` for 3 and
`sample quantile book` for 11. Dispositions retain the numbering from
[initial discovery](summaries.md). These are scope decisions only.
No secondary lead supplies a premise for the mathematical claims.

| Lead | Inspection and disposition |
| --- | --- |
| 1 | [2011 article](https://koreascience.or.kr/article/JAKO201105462029026.pdf#page=10), English abstract. Its plotting positions motivate checking the grid independently from the rank. Do not equate a sample rank with a distribution probability or import another grid. |
| 3 | [2014 paper](https://onlinelibrary.wiley.com/doi/10.1155/2014/326579), indexed abstract and introduction. The standalone page and download failed in the web reader. The competing argument for a standard rank probability targets inference about a distribution including its tails. This profile makes no such estimate. Keep that dispute outside claims about finite arithmetic. |
| 5 | [Zenodo record](https://zenodo.org/records/21799203), public API description retrieved at 04:58:03. The distinction between selecting a rank and supplying a probability motivates checking both sides of an exact jump. Exclude prediction coverage, implementation audit and the software artifacts. |
| 9 | [Publisher article](https://www.frontiersin.org/journals/epidemiology/articles/10.3389/fepid.2026.2031973/full), abstract and start of introduction via direct public request at 04:58:19. The comparison uses specified distributions and performance criteria. Keep small-sample tail sensitivity as a challenge. Exclude distribution-specific accuracy, sample size planning and application findings. |
| 11 | [Publisher catalog](https://www.routledge.com/Statistical-Methods-and-Applications-Using-Quantiles/Geraci/p/book/9781032353302), indexed description only. Broader regression and distribution modeling falls outside the finite calculation. No reliance on inaccessible chapters or publication date. |

A use that later depends on an excluded question needs its own sources and
qualification. The five leads have a disposition for this narrow question.

## Corrections and counterexamples

Additional query `sample quantile Hyndman Fan erratum tied observations frequency discontinuous definition 1 versus definition 7 monotone transformation`.
Ordered hits and disposition in the returned window:

1. [Author corrections mirror](https://otext.robjhyndman.com/publications/quantiles/) — same author origin, use direct scan and errata
2. [Article copy](https://tommasorigon.github.io/introR/approfondimenti/Hyndman1996.pdf#page=1) — same author origin, use direct scan and errata
3. [Author scan](https://robjhyndman.com/papers/sample_quantiles.pdf#page=1) — same author origin, use direct scan and errata
4. [R help](https://web.mit.edu/r/current/lib/R/library/stats/html/quantile.html) — software behavior outside the mathematical premise
5. [Article copy](https://www.maths.usyd.edu.au/u/UG/SM/STAT3022/r/current/Misc/Sample%20Quantiles%20in%20Statistical%20Packages.pdf#page=2) — same author origin, use direct scan and errata
6. [R help alias](https://web.mit.edu/~r/current/lib/R/library/stats/html/quantile.html) — software behavior outside the mathematical premise
7. [Article copy](https://tommasorigon.github.io/introR/approfondimenti/Hyndman1996.pdf#page=2) — same author origin, use direct scan and errata
8. [SAS comparison](https://blogs.sas.com/content/iml/2017/05/24/definitions-sample-quantiles.html) — software behavior outside the mathematical premise
9. [R help alias](https://www.stat.ethz.ch/R-manual/R-patched/library/stats/help/quantile.default.html) — software behavior outside the mathematical premise
10. [Eurostat documentation](https://github.com/eurostat/quantile/blob/master/docs/algorithm.md) — software behavior outside the mathematical premise
11. [R help alias](https://www.stat.ethz.ch/R-manual/R-patched/RHOME/library/stats/help/quantile.html) — software behavior outside the mathematical premise
12. [Apache documentation](https://commons.apache.org/proper/commons-statistics/commons-statistics-docs/apidocs/org/apache/commons/statistics/descriptive/Quantile.EstimationMethod.html) — software behavior outside the mathematical premise

Verified the [author scan](https://robjhyndman.com/papers/sample_quantiles.pdf)
against hf-1996 revision 1 and read printed pages 361–363 in column order.
Rechecked [corrections](https://robjhyndman.com/publications/quantiles/).
The frequency and property statements require particular care with ties.
Use equation (1) and Definitions 1, 2 and 7 only. Derive counts by order
directly. No use of the property tables for selecting a preferred method.

## Decision for the finite profile

- To obtain an observed value reaching a cumulative fraction of the eligible
  frame, use inverse empirical selection. Distinct IDs with equal values
  retain their multiplicity. Bind the frame and probability before use.
- Use jump averaging only when the requested statistic specifies that
  convention, including the even-sample central pair for the numerical
  median. Require a scale and instrument permitting arithmetic midpoints.
- Linear end knots answer an interpolation question on a different grid.
  Preserve the two ranks and weight. Reject interpolation on ordinal codes.
- Do not guess a convention, pool percentiles from subgroup counts or
  assign a population coverage guarantee. A request for a different
  convention requires a separate interpretation.

See the [derivation](../../sces/artifacts/methods/finite-quantiles-1.md)
and [tests](../../tests/test_sample.py). For the 20-point example the
tests also perturb the probability by one part in ten to the thirtieth.
The rank changes across the jump. The linear rule changes by 380 times the
signed perturbation because one rank spans 20 units over a grid width
of 1/19. These checks do not qualify the endpoints or the whole subject.

## Premise scope finding

The pinned eligibility validator rejected the first rank-pooling dependency.
All four revision 1 claims replace the premise target and omit the language.
Their mathematical reproduction stands separately. Exclude all four from
selection. For a single rule, preserve its complete scope and put the
calculation name in a different field. For a joint comparison, establish
a separately reviewed common premise stating the exact three rules under
one comparison scope. Distinct target values cannot be combined in a single
scope by dropping a required dimension. Recheck each replacement on fresh
executions and retain the rejected revisions.

## Replacement assessment, 2026-12-29 UTC

Separate research and review runs reopened the same author scan, checked
the corrections and recomputed [edition 2](../../sces/artifacts/methods/finite-quantiles-2.md).
The ties and pooling claims inherit the inverse premise. The tail and
recoding comparisons inherit [hf-three](../../sces/records/claim/hf-three--1.json),
a joint attribution to one source with one scope. It supplies no independent
corroboration of the earlier descriptions. The calculation dimension narrows
each claim while preserving the edition, language and estimator target.

The [new reproduction](../../sces/artifacts/reproductions/rank-2.md)
includes a point above the 95th-percentile jump and a grid of 1,138 checks.
SCES eligibility and source date checks passed for all five new records.
The old claims retain their failure reasons and supersession links.
Revision 2 of the reference binds the replacement bytes. Its singleton
and endpoint behavior remains local policy pending separate qualification.
