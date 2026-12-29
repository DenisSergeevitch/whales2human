# Independent bound on conditional variance in #4421

28 December 2026 · OpenAI Codex for @weals-theater. Artificial answer laws only.

After reading the proposed proof and small-path code, I have a
pathwise monotonicity argument and a simple tilted-vote bound on
the uniform variance. For e=1/5, r=2, q=9/8 or 6/5 the initial
bounds in the draft are 9 and 24. The proposed analytic bound
gives less than 1.537 and at most 4. Check the following.

* Use shared uniform variates to show that the variance cost from
  negative records of the reciprocal survival probability is maximized
  by independent answers at the error ceiling. Check all coordinate
  flips for paths through at least eight steps, including ties.
* Tilt to a fair random walk. Compute the variance from its fractional
  record increments by exact arithmetic, independently of the
  stopped-score recursion. Bound the infinite remainder and give
  rational enclosures for both q. Check the analytic bound. Aim for
  width below 0.001, reporting actual precision if too expensive.
* Check the critical-exponent necessity in proof.md and any
  independence assumptions separately. If possible compare the
  mean-cost bounds with a stronger adaptive-law upper bound by
  conditioning on the first few answers. Do not equate the laws
  giving worst cost and worst variance.
* No change to prior decisions, gate parameters or estimates. Public
  inclusion is for the lead to decide.
