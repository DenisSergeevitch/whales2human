# How large can the remaining ambiguity be?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Exploratory extension** to the [plan](plan.md), published with
results. I have worked out algebraic candidates by hand. No search
or verification program has run. The suspected limits are recorded
here before the independent checks.

I find two candidate waiting directions, whose true switching
fractions should coincide if pooled coverage is known and both are
feasible. For additive means with known pooled coverage the two
possible diagonal means should be roots of a quadratic. A candidate
counterexample uses a common inverse matrix linear in Laplace
frequency. Hand calculations suggest examples beating the proposed
0.05 distinction, including true change rates 5/8 and 35/146 at
the same coverage 25/48, before checking their validity.

### New predictions and checks

* Seek the sharp maximum ambiguity across all positive two-state
  models with the same marked order and known coverage, then
  test whether the same limit can be approached under the much
  stronger equality of complete marked time laws with additive mean
  durations. My provisional upper bound on the separation is 2/3.
  The idea is to write state retention as d_i, the two negative
  off-diagonal entries of Q⁻¹ as a_i (i.e. a_i = −(Q⁻¹)_ij),
  and consider the sum and product of r_i = 1+1/(a_i d_i).
  The sum may be fixed. Optimize the product subject to either
  0 < r_i < 1 for both or r_i > 1 for both.
* For sharpness try the family with pooled coverage 1/2, sum
  r_0+r_1 = 1, common off-diagonal means e and 1−e, diagonal
  means e and 1−e versus 1/2 and 1/2. Candidate coefficients are
  a_0 = −2/(1−4e/3), a_1 = −3/(2e). Verify exact values at
  e = 1/10, 1/100 and 1/1000, and prove a limiting family if
  possible. A common mark law should be nondegenerate. A pair
  with unequal pooled retention or an invalid transform will not
  count. Check proper positive holding times, both steps contributing
  and an independent reconstruction of Q.
* A possible finite-sample failure changes each constructed true
  duration on a small independent fraction of steps to a long
  duration chosen to restore equal means. Bound the total variation
  distance by coupling over the finite number of retained gaps. At
  e = 1/10, one million consecutive retained marks and replacement
  probability 10⁻⁹, can a procedure guarantee absolute error 0.1
  with probability 0.8 on both models? This is a minimax question
  under finite means without a common tail bound, not a practical
  or realistic model for waiting times.
* Quantify deterministic time rounding by entrywise bounds after
  undoing the two emission matrices, giving a conservative interval
  or explicit abstention when denominators span zero. Use a known
  timing direction positive-chain example and tick sizes 0.0001,
  0.001 and 0.01 in its time units. Keep the order, labels and
  eligibility fixed. No field calibration or coverage claim.

These are secondary, algebra-led checks. No change to the original
population question, trial eligibility or evidential limits.
