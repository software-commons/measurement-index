# Finite order calculations, edition 2

Use exact rational probabilities strictly between zero and one. Keep all
observations, including repeated values. Sort nondecreasingly and label
ranks from one to n, n at least two. For ties and pooling use hf-inverse revision 1.
For the tail and recoding comparisons use hf-three revision 1.
Each derivation retains the premise edition, language and target. Use ordinary
real arithmetic and exact fractions for numerical checks. No inference
about a generating distribution enters these calculations.

For inverse selection choose the least integer k at least np. Count both
strictly smaller and weakly smaller observations. For jump averaging change
the result only if np is integral, in which case take the midpoint of ranks
k and k+1. For linear end knots interpolate at rank 1 + (n−1)p between
the bracketing order statistics. If integral take the value at that rank.

## ties

For an ordered finite real sample, the inverse empirical selection at interior probability p has fewer than np observations strictly below it and at least np at or below it. The latter count can exceed the selected rank.

For k = ceiling(np), at most k−1 observations are strictly below the selected value, and k−1 < np. At least k are at or below it and k ≥ np. For (1,2,2) and p = 1/2, rank 2 has counts 1 and 3. With distinct values (1,2,3), the counts are 1 and 2.

## pooling

Group sizes and group inverse empirical half quantiles do not in general determine the pooled inverse empirical half quantile.

Two disjoint groups of size three each select their second rank. Groups (0,0,0) and (0,10,10) give 0 and 10. Groups (0,0,10) and (10,10,10) give the same pair. The third pooled rank is respectively 0 and 10, so no function of the shared summaries alone always recovers the result.

## tail

For nineteen zeros followed by 20 at p = 19/20, the inverse empirical, jump average and linear end knot quantiles are respectively 0, 10 and 1.

At n = 20 the product np equals 19. Definition 1 selects zero and Definition 2 averages ranks 19 and 20 to give 10. Definition 7 uses the position 1 + 19p = 19 + 1/20, giving 1. At p = 9/10 all three give zero, so disagreement is conditional.

## recoding

Strictly increasing recoding commutes with inverse empirical selection. It can fail to commute with jump averaging and linear end knot interpolation.

The recoding preserves order including equality, leaving the selected rank unchanged. With (1,3) and p = 1/2 the inverse gives 1. Both averages give 2. Cubing gives (1,27) with inverse 1 and averages 14, whereas cubing 2 gives 8. Translation by one preserves both averages in this example.

The examples demonstrate possibility or disprove universal substitution.
They do not identify an optimal convention. None licenses an estimate for
an unobserved population, a pooling rule for dependent groups or averaging
of codes whose differences have no interpretation.
