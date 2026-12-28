# Does the correct second contribute to the rise gain?

On the same 68 Dominica windows (19 and 31 March and 1 April 2015)
as [#4046](https://github.com/DenisSergeevitch/whales2human/pull/4046),
a gain that persists unchanged after randomly reordering predicted
one-second rises needs no alignment between predicted and observed
seconds. Audit that unresolved explanation on these spent dates.

Keep model 137, forecast origin, all paths and parent support. Compare
the parent's gain with the gain when each forecast's first four rises
are assigned uniformly at random to the four seconds without replacement.
Keep truth fixed. Take exact expected absolute loss before averaging,
including separate losses for the two matched calls. Subtract shuffled
gain from original gain. Positive means correct alignment helped actual
timing more than the control. Require the mean over seconds 1–4 to
exceed 1e-10 m with support against both speed and borrowed calls, both
with and without the third March 19 score. Any failure rejects this
specific attribution. No reselection. Keep the date weighting and omit
only in scoring. Print both gains and daily differences.

Report each of those four contributions and, separately, the mean
difference under permutation of all five steps as a boundary check
because #4046 lost in second five. Ten batches of 100 models by these
five summaries by four contrasts are dependent diagnostics. Verify
parent gains and support and reconstruct independently. Stop here.
Even a positive difference could reflect a shared dive phase. A new
response test needs paired continuous audio and depth with source and
arrival verified across dives.
