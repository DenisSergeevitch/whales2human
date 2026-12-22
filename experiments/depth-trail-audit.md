# T-798 · Freeze after development

First run failed on a misnamed velocity field, fixed to #210 linear.
Next run computed day 119 then stopped at 078 because its single
trial has no nonzero circular rotation. Keep its unchanged score
as identity in that column and show the 119/090 mean separately.
No cue or forecast changed. Development MAE was 0.3511 m for
history vs 0.5156 m for transfer with equal dates.

Before 091, add diagnostic bounds. Absolute loss is convex in a
nonnegative multiplier of the update. A nonnegative right slope
at zero rules out improving the mean with any smaller positive
multiplier. Also let each trial choose whichever role assignment
minimizes added loss at fixed weight. This oracle can refute
robustness, never validate identity. Score the same diagnostics
on the separate, previously used date. Independently re-read S01
and sensor data using only selected line numbers to rebuild history,
truth, cues and scores. No new hypothesis on the spent sample.

The development right derivative averaged −0.04236 m per planned
step, so a smaller weight could help. Before opening 091, minimize
equal-date development error over zero and every residual crossing
in [0, 0.1], choosing the smallest minimizer. This exhausts the
piecewise linear objective. Carry that fitted weight unchanged to
091 as a secondary sensitivity. Fit again omitting each development
date to check dependence. Keep the planned 10% verdict.

## Can a better choice of calls rescue the fixed step?

Post hoc after reading all four date summaries in 05e85aee.
Keep #798 selection, roles, history, target, horizon and 10% step.
Allow hindsight to move the even flags anywhere on the same date,
keeping their count. Minimize mean absolute error. Compare with
history and the original 0.020 m development threshold, check each
date omission and April separately. Also allow any number of flags
to see what the count constraint costs. Report the largest update
count that can strictly beat history per date. Verify by independent
dynamic programming on the source replay. These bounds can rule
out changing only which calls trigger at that frequency on this
sample. They cannot validate a new forecast.
