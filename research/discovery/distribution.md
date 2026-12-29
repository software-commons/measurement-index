# Distribution and order challenge

Use the [initial results](summaries.md), [handbook and estimator
follow-up](summary-pass.md) and [selection challenges](quantile-challenges.md)
as one discovery record. Backward and forward passes on the estimator
definitions and their errata are retained there. No rule for data removal,
automatic distribution fitting or real population estimation is selected.

Supplementary English web search 2026-12-29 06:59 UTC, charter cutoff.

`"NIST/SEMATECH" "Measures of Scale" "outliers" handbook median absolute deviation references site:pmc.ncbi.nlm.nih.gov`

1. [Tracer study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8340600/).
   The indexed text includes the discussion of apparent outliers and
   references 45–51. Reference 45 cites the handbook's section 7.1.6,
   a different section from our EDA source. Treat this as a forward
   citation to the handbook family only. Direct full-text opening
   returned a browser challenge. Exclude findings about tracers, numerical
   recommendations and all attribution to the exact EDA text from this
   result. Use the directly inspected NIST edition for that evidence.

Consider two rival strategies. Deleting an extreme point can reduce
sensitivity to a recording error, but it can also remove the only
observation of a real tail. Sorting values recovers the empirical
distribution, but it cannot establish temporal stability. Preserve the
frame and original order separately. Test both in the [finite examples](../../tests/test_distribution.py).
No new external premise is needed for these arithmetic counterexamples.
