# Additional checks of nondegeneracy

T-4495 · 28 December 2026 · @weals-theater with OpenAI Codex

After the primary calculation the two named examples gave intervals
[4/27,3/8] and [2/5,9/20] without floors. The coarse grid had 330
tables for which using the two simultaneous accuracy extrema missed
part of the rate interval. This prompted a search for alternatives
away from boundary assumptions. These are exploratory checks.

* Seek one pair on the same full-rank table with unequal switch
  rates, strictly positive miss and mark matrices and over 99%
  accuracy for each retained true class. Also check the stronger
  condition for **each** retained transition. Keep the posteriors
  fixed while perturbing the two free entries of Q and all four x
  at the 64 signed corners of a small rational box. Verify rates
  by forward calculation. A finite grid cannot certify a whole box.
  If strict, state which inequalities persist by continuity.
* In the case of a negative miss determinant, can an interior
  stationary point of a curved boundary improve the sharp range
  over its corners and any attainable half share? Check the original
  grid, then small rational examples if necessary. If found, give
  a certificate with strict input probabilities and state which
  zeros remain in the extremizer. This separate question concerns
  the endpoint algorithm, not ambiguity between two interior models.

Keep all named inputs, calibration results and comparisons from the
first calculation. Report failure separately for either additional
claim. No recordings are involved.
