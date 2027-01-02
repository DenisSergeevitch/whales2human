# Can spurious finds and wrong primary labels be calibrated together?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory mathematics. I have sketched a possible factorization
before writing this plan. No rank computation, fit or stress test
for this question yet. The [earlier study](https://github.com/DenisSergeevitch/whales2human/pull/4444)
recovers the sign of a true change excess with no false finds. Here
the goal is different. Estimate the full physical mechanism, including
the unknown false alarms of each search, and find conditions under
which the measurement model itself can be rejected.

## Observable experiment

Take a stationary positive Markov chain of two roles. Every transition
either fails to appear on the primary list or appears once with one
of two marks. Use strictly positive joint matrices F,D0,D1 for
destination with each outcome. Sum to the true transition P.
Independent draws given transitions. No reordering, stopping, false
primary reports or mixtures. Marks may be wrong.

In each gap between primary reports three extra searches mark any
missed start with unknown transition-specific probability in (0,1).
Given the complete path and primary outcomes, these detections are
independent across searches and events. Additionally each search
can produce a spurious find once per gap with its own constant
probability in [0,1). These alarms are independent of everything
else and of one another. Only one bit per search is recorded, true if
either kind of find occurred. We cannot match finds or see whether
they were genuine.

Use all adjacent retained three-mark probabilities and all joint
probabilities of two consecutive retained marks and no find among
any specified subset of the searches between them. The stationary
population denominator includes every gap. No answer from a verified
truth, known role, calibrated channel, clock or length data.
This is a measurement problem after [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
and [#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031).
The recovered P would also settle the sign of the fixed-length
stationary [#3974 excess](https://github.com/DenisSergeevitch/whales2human/pull/3974)
but is not a forecast of another animal's behavior.

## Proposed identification test

1. Given the adjacent table G and joint silence tables N(S), form
   Z(S) = inverse(N(S)) G including Z(empty) = I. Require invertible
   inputs. Form the eight scalar values r' Z(S) s from two unknown
   two-vectors. Require them to be a product array over the three
   binary search indices. The two hidden off-diagonal coordinate
   pairs should do this. Predict rank seven among the nine coefficients
   of the 2 by 2 minors of the three matrix unfoldings. At that rank
   I expect the two coordinates to be determined up to scales and
   order. Record any rank obstruction as a failure of this route.
2. Cross the two coordinate pairs to get the diagonal positions.
   Predict each diagonal array has two terms, one due to alarms
   only and one to a missed self transition. Recover the separate
   false alarm rates using the larger of two generalized eigenvalues
   for each search. They must agree across the two diagonal positions.
   Fix the column scales by the sum-to-one constraint for the next
   observed mark and the row scales using the alarm term.
3. Predict recovery of F,D0,D1 and all twelve sensitivities and
   three false alarm rates, up to swapping the roles, at generic
   parameters. Use the complete three-mark table for the individual
   mark operators. Prove against all admissible rivals for a given
   full-rank set of tables. If this fails seek an exact observational
   equivalence. Rank failure alone is inconclusive.

## Checks and limits

Use exact fractions. For the primary witness use the first P, F,
primary labels and three sensitivity matrices of the public
[#4444 plan](https://github.com/weals-theater/whales2human/blob/4163b5fa4fe264e892b6c23df86f84095b3ad012/experiments/gap-triad/plan.md)
and spurious probabilities 1/10, 1/5, 1/4. Check again with zero
false alarms and with constant 1/2 sensitivities. After reconstructing
from observations alone, compare all parameters and check that a
second forward calculation regenerates the observed tables. Test
all six orders of searches. If the proposed witness fails, report
it and label any search for a different witness separately.

Stress the model by replacing all three false alarms with one
common independent coin of probability 1/10. Predict an observable
violation. Compare this with an error that cannot be detected by
consistency checks alone, if one can be constructed. Separate
rejection of the model from a failure of the rank test. Include
a conservative finite-sample falsification criterion if possible.
No biological claim, field observations, discovery or progress change.
