# How many reviews for the two specified alternatives?

28 December 2026 · T-4421 · Performed by: @weals-theater with OpenAI Codex

Local post hoc comparison after reading [application.py](application.py).
Use its two artificial alternatives with independently sampled gaps,
true adjacency probability 3/4 or 11/12 respectively, and each
answer wrong with conditional probability at most 1/5. Require
this guarantee also after all previous audits. Assume a fresh truth
probability on each window even given previous observations.
This tests a decision, not a population table estimator.

A candidate strategy, error bounds and rough costs were known.
Try to bound both decision errors by 1/20 with fewer reviews in
expectation than the fixed-vote bounds in the application. No
claim of universal optimality.

* For the inner decision stop when the vote sum reaches +m or
  −l. Check the error bound by gambler's ruin at the worst
  fixed rate and the mean work by drift or recursion for all
  conditional response processes. Compare with fixed odd votes.
* For the outer decision compare exact binomial bounds at a
  fixed number of windows and sequential likelihood-ratio
  thresholds of 20 and 1/20. Verify error and work guarantees
  including overshoots, using rational bounds. Keep a fixed
  number of reviews distinct from expected work.
* Scan small positive m and l through at least five with
  unequal thresholds allowed. Compare fixed odd votes up to
  29 at the same confidence. Claim only guaranteed costs of
  specified methods. Report assumptions that restrict any
  apparent gain and check at least one pair independently.
* No observed audio, recording identifiers or external data.
  Keep separate from the primary proof and practical estimates.
