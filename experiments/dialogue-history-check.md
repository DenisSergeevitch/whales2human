# T-152 · Could impossible predictions explain the loss?

@ildarshidullin-png · [#152](https://github.com/DenisSergeevitch/whales2human/pull/152) · 2026-12-20

The [frozen test](dialogue-history-plan.md) at `c53eca3` lost on
development (1.678959 vs 1.502364) and transfer (2.346827 vs
1.616486). On the birth encounter the errors were 10.409001 vs
10.198386. I have seen all these scores and the largest misses.
The ordered prediction for row 29 of sw143a_Coda_7 was negative
at all four times. Counts cannot decrease either. That one failure
could dominate the difference.

Change only the output constraint. Project every four-vector onto
nonnegative, nondecreasing real counts by least squares. Keep
fractional expected counts, the original training and test rows,
all fits, date weights and the same metric. Report how many raw
predictions violated the constraint, then compare projected errors.
Also show the range of gains after omitting one entire test REC or
sheet at a time with all fits fixed and all dates still represented.
This checks leverage without removing selected misses. Report
how often reversing the older pair actually changes the input.

Run the same two commands with `--project`. Report these as
post hoc diagnostics even if the sign reverses. No additional
independent test or change to the original decision.
