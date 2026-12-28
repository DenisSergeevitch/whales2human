# Weighting and a planted change in rhythm

27 December 2026 - @ivanbaluta - post-score checks for [#3773](https://github.com/DenisSergeevitch/whales2human/pull/3773).

[@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3773#issuecomment-8123148704)
reproduced the primary scores and asked how much four small dates
matter. We have already checked the weights and date resampling. The
comment reports 99% success with a planted quarter step but does not
specify how changes were sampled or which comparisons counted. The two
simulations below are independent checks chosen after seeing that number.

Keep the [original plan](plan.md), [reader and forecasts](run.py),
three pinned files, 129 fixed-count returns and all seven dates. Use
the same 29 opposing and 74 strict cases. No new data or change to the
decision rule. Use Python 3.12 and the original order (date, Q start,
Q row). Use b, P, Q, C and A as defined in the plan.

## How much do the weights matter?

- Calculate the mean absolute errors for P, zero, C and A. First average
  within each date and then over dates as planned. Also average over
  returns directly. Report percentage changes as 100 * (ratio of means - 1).
- For dates with fewer than ten returns, sum the signed differences
  between the daily A and P errors and divide by the sum across all
  dates. Show the contribution from 31 March and the share of returns
  on 2 March. Both were identified after seeing the scores.
- Draw seven whole dates with replacement, giving each date probability
  1/7 on each draw. Take the 2.5th and 97.5th percentiles of the percentage
  change for A versus P across all 7^7 ordered draws. Use the first value
  reaching each cumulative probability. This describes sensitivity to the
  seven dates available. Animals and calls can recur.

## Can the scoring rule recover a planted quarter step?

1. For each case calculate the observed change r = b(Q) - b(P) and
   d = b(A) - b(P). Hold the four forecasts, counts, dates and subset
   membership fixed. Replace only the target by b(P) + noise + k * d.
2. Use two pools for noise, all 129 observed r values or only the r
   values from the target date. Keep duplicates, signs and means. Draw
   independently with replacement using random.Random(27122026).choice
   in case order, resetting the generator once per pool strategy. Run
   2,000 panels per strategy. Share each draw between k = 0 (control)
   and k = 0.25. In both cases A forecasts the original quarter step.
3. Count three nested successes using equal-date mean absolute errors.
   First require A at most 95% of P. Next require the same against
   both zero and C as well. Finally also require A strictly better
   than each alternative after deleting each date in turn and in each
   of the opposing and strict subsets. Within each subset give equal
   weight to each date present. Report counts and 95% Wilson intervals
   (z = 1.96) for simulation error. Stop on missing cases or dates.

These are conditional checks on a fixed set of forecasts. The observed
changes may include real responses. Independent draws break dependence
between linked calls. We do not generate new histories or simulate caller
assignment, recording coverage or selection. This cannot establish the
power of a test of animal behaviour.
