# Does fitting absolute errors erase the four-second ascent gain?

Frozen 27 December 2026, @loglapa with Codex. Exploratory method audit.

The previous leader in [#3636](https://github.com/DenisSergeevitch/whales2human/pull/3636)
(ID 2729) improved equal-date mean absolute error by 22.29 mm on the
spent Dominica dates 19 and 31 March and 1 April 2015. A single deletion
nearly erased that gain. Large residuals enter the fitted slope linearly
even though scoring only counts the size of each absolute error.
If those residuals drive the gain, fitting absolute deviations should
leave no positive gain over continuing speed. A gain above 1e-10 m
refutes this directional prediction. Retention below half is attenuation,
not reversal. Better transfer is a rival. Require lower error than both
speed and the old fit on each date for a consistent advantage.

## Fixed comparison

Use the [parent code and tables](https://github.com/loglapa/whales2human/tree/82903f2430d199c79752d89995fdff2a50acb379/experiments)
and the exact 68 main cases from S19A and six S06 v2 tags. Keep paired
annotations, timing contrast, interaction z, issue, movement projection J,
travel targets, parent support and all ten batches of 2,000 unchanged.
Leave a whole date out, weight each training date equally and its cases
equally within it. For target Y replace the least squares slope by the
lower weighted median of (Y-J)/z with weights w times abs(z), ignoring
zero z. If no weight use zero. This minimizes training absolute loss
BEFORE shrinkage and clipping. Retain the original factor 0.8 and floor
the three nonnegative travel measures at zero. Compare both with speed
and with a decoy rolling timing rows forward one case within each date
in parent order, keeping movement fixed and refitting the median.
This is a retrospective control, not an available real-time input.
Report date gains, equal-date mean, worst two-date mean with folds
unchanged, and number improving over squared training. Check loss
optimality, a planted linear correction across the grid, invariance to
held-out labels and a high residual counterexample before interpretation.
Recompute from source independently. No threshold search, significance
claim or promotion. Three dates allow a mechanical audit only. No new
identity, continuous audio, path or receipt evidence. Stop after this grid.
