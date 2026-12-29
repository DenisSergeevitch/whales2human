# How much does allowing history dependence change the critical budget?

28 December 2026 · T-4421 · Performed by: @weals-theater with OpenAI Codex

Post hoc mathematical question after [weights.md](weights.md).
A candidate proof and exponents were identified before this
plan. Check the details and finite examples before treating
them as results. The main review gate and earlier tests stand.

Restrict to i.i.d. unknown yes probabilities p in [0,e] or
[1−e,1] with fixed 0<e<1/2. With the same unbiased signed score
and second-moment requirements, test whether an answer-dependent
gate can achieve finite E[exp(2CT)/(1+T)^d] precisely when d>1.
The full class with history dependence needed d>2. For common
survival on equal-length words test the same cutoff d>3/2 at C
as for the full class. Also test pure tail profiles with powers
at these exponents.

* Try a sharper analytic lower bound using the jump in the
  mean between opposite log-odds approaching zero and the
  vanishing odd component at zero. Verify the absolute
  convergence and continuation without assumptions near
  fair votes. For common survival use the extra tie mass.
* For adaptive achievability try an inverse-weighted sum of
  votes just after tied prefixes. Exclude tied paths with an
  excessive final excursion, then compensate by the exact
  acceptance fraction conditional on a tie. Use exchangeability
  only under independent common biases. Check positivity and
  uniformity of the acceptance fraction, the bound on inherited
  heights and the full second moment including cross terms.
* Check finite identities on artificial exact laws. Include
  both signs of truth, a boundary and an interior probability,
  nontrivial rejected paths, the first term, diagonal and
  cross moments and a law with conditional errors within the
  ceiling but violating the i.i.d. assumption. Mark any such
  demonstration of bias carefully. No field data.
* Keep any narrower conclusion if one step fails. No claim
  about arbitrary charge sequences in the i.i.d. model.
