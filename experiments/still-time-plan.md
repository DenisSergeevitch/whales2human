# Does a wide first gap predict longer vertical pauses?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

A more widely spaced pair of nonwearer marks could predict more time
with little pressure change in the next 8 s on a potential recipient's tag.
This is dwell time, distinct from a direction change, total distance,
reversed travel or angular movement (#670 and #693). A slow-moving
wearer may already make widely spaced marks easier to detect.
Use all S19A nonwearer openings with positive first gap and no wearer start
from one second before onset through mark two. Require 20 s of history
and 9 s forward S06 coverage, with #453 release cuts. Identity, previous
end times and physical rest are not inferred. These dates have been reused.

At the tick at or before mark two, predict the count of the following
eight disjoint seconds with absolute net depth change at most 0.1 m.
Control for pressure, last two signed one-second changes, quiet counts in
each of the preceding two 8 s blocks and both role onset counts in 15 s.
Add log first gap, expecting positive slope. Clip forecasts to [0,8].
Compare equally date-weighted mean absolute errors to history and
persistence of the latest count. Use training-standardized ridge (unit
penalty, free intercept), leave one date out, 10,000 paired date draws
with predictions fixed. Repeat at 0.05 and 0.2 m, rotate gaps halfway
through each date and repeat scoring on greedy nonoverlapping outcomes.
Reject a nonpositive gain over history or nonpositive slope. Require
beating persistence and rotation, positive lower 95% bound and same sign
on every sensitivity for support. Check labels and fit by a second route.
