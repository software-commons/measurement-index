# Dependence follow-up for question 09

On 2026-12-29 at 07:31–07:32 UTC revisited [composite](composite.md)
for the descriptive claim composite-variation only. The test is whether
propagating a specified joint law through a model itself allocates
output variation to individual sources. No algorithm selection is needed.

## Backward and contrary checks

In the [2008 handbook](https://www.oecd.org/content/dam/oecd/en/publications/reports/2008/08/handbook-on-constructing-composite-indicators-methodology-and-user-guide_g1gh9301/9789264043466-en.pdf)
searched for "uncertainty analysis focuses", "Saisana M.", "Gall M."
and "correlated". Followed PDF page 36 to the references on PDF pages
145, 150 and 151. Gall's comparative vulnerability study and Tarantola's
environmental quality-assurance application supply no controlling
definition for this handbook attribution. Saisana, Tarantola and Saltelli
2005a has a title discrepancy. Matched authors, journal, volume, issue
and pages 307–323 to the publisher. Retain the journal title wording
for lookup. Its abstract discusses both analyses for ranking quality.
No inference from the inaccessible full text.

Web search `site:academic.oup.com Saisana uncertainty sensitivity techniques validation composite indicators 307 2005` returned in order

1. [Publisher abstract inspected](https://academic.oup.com/jrsssa/article-abstract/168/2/307/7084307)
2. [Same issue](https://academic.oup.com/jrsssa/issue/168/2)
3. [Subsequent paper bibliography](https://academic.oup.com/jrsssa/advance-article-pdf/doi/10.1093/jrsssa/qnae060/58662315/qnae060.pdf#page=20)
4. [Alternative method bibliography](https://academic.oup.com/jrsssc/advance-article-pdf/doi/10.1093/jrsssc/qlad023/49585830/qlad023.pdf#page=23)
5. [Duplicate of 3](https://academic.oup.com/jrsssa/advance-article-pdf/doi/10.1093/jrsssa/qnae060/58662315/qnae060.pdf#page=14)
6. [Duplicate of 3](https://academic.oup.com/jrsssa/advance-article-pdf/doi/10.1093/jrsssa/qnae060/58662315/qnae060.pdf#page=2)

The strongest challenge is that a variance decomposition might already
supply contributions. Check handbook PDF pages 125–126 for the limits
under dependence. For Y = X + Z with X = Z and unit variances, the
output variance is 4. Assigning the shared term wholly to X, wholly to
Z or splitting it gives (3,1), (1,3) or (2,2). All preserve the total.
Even if a method computes both results at once, an allocation convention
adds information. Keep the distinction and require an explicit convention.
No evidence here qualifies any of these allocations.

## Forward pass and remaining leads

PubMed 28867964, searched for Handbook, did not establish a citation.
OpenAlex DOI 10.1787/9789264043466-en resolved to W2794549094.
The uncertainty sensitivity search was rate limited. Used a fixed
[forward frame](https://api.openalex.org/works?filter=cites:W2794549094,to_publication_date:2026-12-28&per_page=5&select=id,title,doi&sort=cited_by_count:desc)
instead. In returned order, W4241219410 innovation guidance, W2783489174
methodological review, W4230112572 green growth, W2049576643 vulnerability
and W3118491524 wellbeing weights. The review could inform choice of
aggregation methods. The [publisher page](https://link.springer.com/article/10.1007/s11205-017-1832-9)
failed to open. No argument here requires that choice. Exclude remaining
applications and weighting policy from the scoped attribution.

Rechecked ranks 3, 4, 6, 8, 11, 14, 15 and 19 of the original 20 by
OpenAlex identifier for title and DOI. For [rank 4](https://www.frontiersin.org/journals/climate/articles/10.3389/fclim.2022.1019888/full)
searched the paper for sensitivity analysis. The tourism example examines
changes in risk under interventions. That different target reinforces
the need to identify the requested effect. It cannot settle attribution
of shared variance. Ranks 3 and 19 concern spatial or sampling models,
6 and 8 general sensitivity background, 11 bibliometrics and 14–15 weight
selection. None controls the 2008 wording or the exact example. Keep the
original triage for 1–2 (separate coefficient question and edition),
5, 7, 9–10, 12–13 and 16–18, 20 (applications and alternative methods).
No new source is used as a governing premise. Stop for 09 only. Keep
weighting, ranking, construction and algorithm questions separate.
