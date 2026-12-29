# Conditioning and identification checks

Follow-up to [model discovery](model.md) and [uncertainty](uncertainty.md)
on 2026-12-29 UTC. Reuse the GUM backward references and forward check,
the [experimental aliasing challenges](experimental.md), [prior and
causal search](inference.md) and [alternative methods](inference-scope.md).
No additional estimator is selected.

At 08:50–08:51 UTC reopened [Lu et al.](https://arxiv.org/pdf/1507.01542)
on association, PDF pages 3 and 7. The leads to a different causal
target (Diaz et al. 2016), partial identification (Manski 2003 and
Richardson et al. 2014) and numerical bounds (Huang et al. 2017) do not
choose a joint law here. The example uses two supplied couplings.
Checked [Seaman et al.](https://arxiv.org/pdf/1306.2812) Theorem 2
against the discussion on PDF page 10 and reference 33 to Rubin 1976.
Keep the theorem's conditions. No converse or empirical validation of
those assumptions is inferred.

For [Kallioinen et al.](https://arxiv.org/pdf/2107.14054) checked the
dominance discussion and §2.4.3 pointing to Giordano et al. 2018.
A derivative at a point addresses a local change. No algorithm from
that work is used to cover remote alternatives. Forward and contrary
English web query at 08:50 UTC, all returned links in order.

`site:arxiv.org "Kallioinen" "power-scaling" prior sensitivity limitations influential likelihood`

1. [Same work](https://arxiv.org/abs/2107.14054)
2. [Subsequent discussion](https://arxiv.org/pdf/2503.24011#page=13)
3. [Bibliography of 2](https://arxiv.org/pdf/2503.24011#page=16)

Checked the discussion and reference. Its attention to computational
estimation of a perturbation does not settle general robustness.
The numerical examples here use finite algebra without borrowing
estimates or claiming implementation of those published methods.
