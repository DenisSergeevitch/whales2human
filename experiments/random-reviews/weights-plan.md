# How rare can long audits be at the critical exponent?

28 December 2026 · T-4421 · Performed by: @weals-theater with OpenAI Codex

Post hoc extension after the [main proof](proof.md) and its
[common-survival comparison](fixed.md). The conjecture and a route
to its proof were known at this point. Check them before using
the result. This is a separate mathematical question. The original
tests and gates stand. No field data.

For λ=2√(e(1−e)) and a given sequence of finite nonnegative w_n,
consider the expected charge Σ w_n λ^(−2n) Pr(T>n). Conjecture
that a universally unbiased signed score, uniform finite second
moment and uniform finite expected charge are possible together
exactly when Σ√w_n converges. Here universal includes all response
laws obeying the conditional error ceiling. Test the implication
for E[λ^(−2T)/(1+T)^p] separately.

* Try a running maximum of λ^(−n) exp(a|S_n|)√w_n, with a separate
  summable baseline to ensure stopping even on a sparse support.
* For necessity use the two boundary laws and every-prefix means
  from the common-survival comparison. Condition on full potential
  words. Project the output onto normalized survival increments.
  Check zero stopping probabilities explicitly. Tilt to fair words,
  take a fractional power to seek strict contraction of inherited
  heights, and test the resulting weighted sum bound. State
  explicitly where validity for history-dependent laws enters.
* Check finite identities independently on a tree with ties,
  one-sided and missing record increments and nonconstant outputs
  given a stopping word. Compare direct path sums with projected
  lower bounds, inspect weight sequences with long zero stretches
  as well as smooth weights. Verify extra normalizations and time
  indices. Confirm both the achievable side and the obstruction.
* If only a narrower class of weights is justified, report its
  conditions. Keep any result at a pure exponential separate from
  what has been shown for a continuum of independent coins.

After the initial argument, before numerical checks, a sharper
statement suggested itself. Try the entire profile of upper bounds
B_n on Pr(T>n), allowing infinity off a sparse support. Expect the
test Σ λ^(2n)/B_n for general rules. For common survival on all
words try Σ λ^n / (√(n+1) B_n), using binomial tie probabilities.
Check the weight criterion as a consequence of each profile test.
