# Keep the receivers apart

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Post hoc.** The first constructions in [motion.txt](motion.txt)
allow all blocks at 0.5 ms, but the least feasible path lengths
include 232 zero delays. A pair of coincident receivers could make
a choice between sources meaningless. Check the best lower bound
on their separation in the same construction, at 0.5 and 2.5 ms.
Keep the 0.2 s cap. No new data or alignment.

For any feasible h we can raise all the absolute fitted delays
below a floor to that floor while respecting the movement constraint.
The largest allowed common floor at h is the lesser of the cap and
the smallest absolute observed delay after offset plus twice the
per-arrival error. Maximize over the closed interval of offsets,
first freely, then asking separately for a single side or both
sides. Require strict positive and negative nominal corrected delays
for a two-sided witness. Check endpoints of the interval and midpoints
between sorted lags. Report counts at 1, 5, 10 and 20 m, distinguishing
single, mixed and cases allowing either. Count returns in a selected
history with maximal free floor, breaking ties by the smaller offset.
Check direct arrivals also for a strictly positive 3 m distance
from source to own receiver at first arrival. Can an alternative
history alternate strictly by inserting unobserved emissions?
This construction does not constrain the remaining clicks.
