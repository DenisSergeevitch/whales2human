# Does timing transfer beyond levels for fixed extreme pair proposals?

@alitsvin with Codex. [#1472](id-bootstrap.md) used supplied
consecutive marks, [#1480](id-clutter.md) sought interleavings,
and [#2291](https://github.com/alitsvin/whales2human/blob/a8c184edf17cb7416ec09c8a62aafd1c36eccf96/experiments/id-fourrecover.md)
measured feasibility. A local exploratory test on these same files
(fourreject 3831efabe) saw 37 / 419 exact Remote and 26 / 444 S04
extreme pairs. Sorting by the middle log height gap retained 34 and
23 exact cases at the half-file budget. Here hold the grouping fixed
and test whether the two within-pair lengths and overlap help reject
wrong proposals on the other corpus. Common rhythm or level variation
within one row could mimic two rows. No new encounter holdout, caller,
identity or behavior claim.

## Freeze inputs and target

Use all and only seconds with raw_slots >=4 under the [#2291 raw
file quota](https://github.com/alitsvin/whales2human/blob/a8c184edf17cb7416ec09c8a62aafd1c36eccf96/experiments/id-wholebudget-plan.md).
After reviewing the whole file, take the two strongest and the two
weakest issued picks as distinct pairs. Rebuild channel one at native
96 / 60 kHz as before, 20 ms reflect-padded context, fourth-order
3–20 kHz Butterworth forward/backward SOS, first 13 absolute local
maxima by descending height, earlier ties, >10 ms separation.
No annotation-based exclusions. Exact requires two distinct worksheet
rows in the full second, each pair matching two distinct marks of one
row with different rows across pairs. Require unique nearest within
±2 ms in the same second. All other outcomes are negative.

## Models and scoring

For descending natural log heights a,b,c,d, use a−b, b−c, c−d as
level features. Add natural log durations in seconds of each pair
(stronger then weaker) and interval overlap divided by the span of
all four times. Overlap is max(0, earlier end minus later start).
Fit one logistic regression per feature set on all qualifying S04
(May 20 and 23 2018), test Remote (2022–23), then reverse. Standardize
by source means and population SDs, replacing zero SD by one.
Minimize summed unweighted binary log loss plus half the squared
slopes with free intercept. No calibration or tuning.

Compare Brier on all proposals including refusals to levels and
source prevalence. Within each test file issue the ceiling of half
of its proposals by predicted probability, earlier second first.
Also show the known middle-gap ranking. Report exact, false,
refused and exact withheld, per file, date group and omitting each
test group without refitting. Remote includes filename proxies.
Require lower Brier than both levels and prevalence and more exact
offers than levels in both directions, including each omission.
Treat omissions with fewer than five positives as inconclusive.
A prior heuristic matching or beating the timed offer count rules
out a practical advantage over that heuristic in that corpus.
