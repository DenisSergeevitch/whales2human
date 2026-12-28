# What if both clock rates and both depths are uncertain?

T-3971 · 27 December 2026 · After the [first calculation](plan.md)
and before this extension. At 281 m we saw 56 D and zero E exclusions
in 67 comparisons, 33 and zero in the 43 with peaks measured again.
At 89.037 m we excluded 43 and 31 E respectively. Those conditional
counts could reflect a wrong common calibration. Retain them.

Use the same complete panels, catalogue and remeasured peaks separately.
Keep the same choices, assignments and errors. This time grant each
receiver any constant positive sample rate, so 32 samples per gap
(also 64 together as a stress) is a **sample** tolerance. No longer
convert it to a known duration. Require a common flat geometry with each
depth anywhere from 868 to 900 m inclusive, the two values already used.
This range tests assumptions, with no coverage guarantee. Retain the
short-gap domain and unrestricted source depths. Each row can have
its own source position. Compare horizontal spacings, not slant range.

## Pre-score derivation and checks

For measured positive sample gaps u, v at stations 1 and 2, an allowed
sample ratio v/u lies in [L,U] with L = (v−e)/(u+e) and
U = (v+e)/(u−e), e the gap allowance. Use **only E** for this calibration
challenge, since that class proposes a common return. If any E gap is
not greater than e stop that calculation and report it. The true time
ratio is multiplied by the unknown common rate ratio. The smallest
multiplicative spread is R = max(1, max L / min U). I predict the squared
minimum positive-baseline infimum is

    max(0, hk (R + 1/R) − h² − k²),

minimized over the four corners of the allowed depth box. Prove it and
check by independently intersecting admissible rate intervals. Report
the two limiting comparisons, and require every permitted joint fit to
use one common depth pair. If the formula fails, withdraw the claim.

1. Can a common rate ratio rescue 89.037 m? Predict no, across the panel
   and after each single-date omission at 32 samples. Report the floor
   in metres and maximum E count that can fit 89.037 m and 281 m.
   At a given baseline maximize over subsets. For each possible largest
   L keep all intervals with no larger L whose U is large enough for
   the spread test. Give the maximum. Report the minimum spacing for
   at least 90% of the E panel as a contamination check, rounding the
   count up. No claim about which marks to remove.
2. Also allow the rate ratio to differ by date, then by file pair,
   with depths fixed across groups. Report the floor for all E and
   the maximum compatible count at both baselines. These are stronger
   alternatives, not opportunities to select a calibration.
3. A single event with positive gaps cannot exclude any positive
   spacing with a free ratio. As a cross-check return to equal rates
   and allow the two depths to vary even **between** events. Count
   unavoidable D and E exclusions at 281 m and 89.037 m at e = 32, 64.
   For disjoint intervals use 868 m at the station with the smaller
   gap and 900 m at the other to minimize the required spacing.

Repeat offline with `python3 -I experiments/echo-spacing/rates.py`.
This is an exploratory stress test of a joint assignment on the same
selected encounters. Wrong peak choice, propagation and model mismatch
can all defeat the test even at the true spacing.
