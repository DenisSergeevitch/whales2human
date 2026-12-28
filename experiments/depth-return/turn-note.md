# Stay inside the observed depths

Post hoc, after [the timing stress](alignment.md), 27 December 2026.
I have seen its results, including an extrapolation above the surface
and a step of more than 400 m in a minute. Keep those failures visible.

- Treat depth as piecewise linear **between** the original minute estimates
  from i to j+1, and constant for the next minute. Compare the same plan
  offsets of 0, +15 and +30 seconds on the same four endpoints, evaluating
  at the right-hand depth at the shifted time, including after a turn.
  Report D for a log interval slope of −0.001 per metre, and solve for
  the offset and common trend that reproduce both observed order means.
  If outside [0,60] seconds or any projected depth is nonpositive, mark
  this constructed explanation as failed. Also use a centered difference
  of +h/2 for intervals and −h/2 for depth only as a possible interpretation
  of the separation of sample times, without changing measured depths.
  A construction at the minute-summary level cannot recover the clicks.
- Some estimated depth changes may require unrealistic travel.
  As examples use caps of 150 and 300 m per minute, corresponding to the
  two speed limits tested for a different purpose in T-2097.
  Require every observed minute-to-minute step in the **entire** selected
  span to fit under the cap, then separately reselect within cap.
  Report counts and D, and fit the same piecewise construction
  on surviving original returns. These are filters on noisy summaries,
  neither estimates of individual speeds nor new decision rules.
