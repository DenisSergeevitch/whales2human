# Timing and matching checks after the primary result

27 December 2026 · T-3781 · post hoc

I have seen 405 returns and D = +0.02995, below the planned 0.05.
The two estimates may summarize different seconds in a minute. These
checks cannot change the decision. Keep the original pairs and weights.

1. Give both orders the same dates by restricting to dates with both.
Solve D for each such date separately, give dates equal weight and count
positive values. Then require the same recorder on a date as well.
Independently, omit each recorder from the original analysis in turn.
2. Measure sensitivity to a *hypothetical* mismatch in sample times.
On each selected edge continue its measured depth slope locally over
the two endpoints. Generate log interval from **depth alone** at
time offset h seconds from the depth sample. Use a slope of −0.001
per metre as an illustrative scale and h of −30, −15, 0, 15 and 30 s.
Find the common offset that gives the observed D under that example.
Also report the exact product of slope and offset required and the
two order means. Check with the additional fitted common drift.
Check whether the extrapolated depths all remain above zero. No offset
or slope is estimated from individual clicks.
3. Apply the opposite experiment to observed log intervals. Interpolate
on the same two endpoints at a common trial offset. Restrict to the
same returns for all offsets of ±5 s, then ±10 s, then ±15 s, never
extrapolate. Show the baseline at zero on each restricted set. This
cannot change which clicks were aggregated to form the minutes.
4. Recalculate D after reselecting pairs for independent two-point
depth errors ±10 and ±20 m per usable minute. Same generator and
ordered random vectors as the ±5 m test. Disallow nonpositive perturbed
depths in the full consecutive run. Show what fraction of the original
pairs are retained and the distribution over 1,000 trials. The stresses
are examples, not a distribution of actual sensor errors.
