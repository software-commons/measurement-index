# MI-1 question 24 independent synthesis review

Recorded 2026-12-29T08:54:23.6262964Z UTC by conditioning_scope. Candidate 21ad70587197a1ff736f96ed12d8a2476b6bd0fc.

- research/decisions/24.md SHA-256 9795bc4889a4b92e8a3110b0218d8f31cff885e3ab0c6dc1b217e41958410998
- research/discovery/conditioning.md SHA-256 9cd3714ef48963a2973f715474d3c5b828da79a40f41e4369db9ffdf72963724
- tests/test_conditioning.py SHA-256 2b2fbf0df8ed17931de402ed43a670c9ba558ca58e58a72572a65662a9643ded

## Pass for the bounded question

I extracted premise IDs and used the test inputs before reading the decision and discovery narrative. I independently enumerated rational perturbations in tenths of d from −5 to +5 tenths at all four scales. The reciprocal extremes were 2n/3 and 2n, with largest displacement n. Monotone decrease fills the gap between grid points and the larger displacement comes from the lower endpoint since d−e ≤ d+e. At e=0 both endpoints coincide. At e=d a positive lower bound disappears. For a nonzero divisor the scaled derivative has magnitude one, whereas inverse absolute amplification of the residual is 1/|d|. For example d=10^−20 and x=10^20+10^10 give residual magnitude 10^−10 and absolute error 10^10. This checks the distinction between model conditioning and solver behavior.

The off-design triples split evenly between the prediction pairs (1,−1) and (−1,1). All four observed triples agree. Coupling a uniform bit to itself or its complement gives strict benefit frequencies 0 and 1/2. Computing one minus the normalized second-hypothesis weight gave changes 2000/8006001 and 222/667 for the two perturbations. The remaining probabilities 2/3 and 1/3 cross half. These finite substitutions establish neither identification from margins nor a general diagnostic. For the variance check take a symmetric ±2 variable paired with itself or its negative. The difference is zero or symmetric ±4, with variance 0 or 16.

I checked supported independent dispositions, both execution claim hashes, six checks and trace digests for gum-propagation revision 2, gum-adequacy, gum-implicit, gum-stability, inference-identification, inference-posterior and inference-dominance at revision 1 for the other six. I reused those source reviews. The superseded propagation scope has no role. Equation (3) applies to the explicit real derivative model. Singular output sensitivity limits the implicit equation. Neither the stability caution nor a residual certifies a solver. The missingness theorem retains its sufficient conditions.

## Discovery and implementation

The assigned model and prior searches have 15 and 20 entries in model.md and inference.md. I applied the uncertainty backward and forward checks, experimental alias limits and prior correction and follow-up records to this question separately. The inference-scope.md verdict itself covers 08 only. For 24 prior ranks 1, 3 and 19 could bear on other perturbations or local diagnostics, and ranks 2, 5 and 9 on admissible sets. None changes normalization for supplied finite odds or either explicit coupling. The other entries concern alternative methods and applications. The additional forward discussion, contrary checks and backward leads in conditioning.md leave no required estimator, empirical premise or attribution method unresolved for these examples.

Using ../mi-env/Scripts/python.exe -B, unittest discovery restricted to test_conditioning.py passed four tests and unittest tests.test_uncertainty_limits passed four. The former checks strict comparison abstention, positive separation, possible versus exact zero, aliasing, odds and joint laws. The latter exercises actual correlated covariance propagation and challenges nonlinear adequacy. The examples establish bounded counterexamples and interval behavior only. No blocking finding for question 24. Separate operation coverage, source acquisition and release qualification are outside this review.
