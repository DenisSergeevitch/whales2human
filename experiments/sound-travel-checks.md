# Coverage check after the first independent counts

Two independent implementations from the first plan reported only 2 and 16
targets, and 0/243 and 3/428 hits. Both comparisons are below support.
The second analyst found that many starts fall in gaps or after a buzz.
Keep the primary rule, cutoffs and negative scores. Before fitting any
alternative, add one diagnostic. This is exploratory on the same data.

Allow B's last mark (RC or buzz) to be at most 120 s old instead of
requiring an active RC aged >=2 s. Keep the same timeline, A, horizon,
clocks, splits, increment, support rules and controls. Use age, initial
depth and pitch of this latest mark. Add to both histories two indicators
(current RC, current buzz) plus log1p(seconds since latest end, zero if
active), its square and whether the last mark was a buzz. Keep B's RC
interval and both counts. Thus the unavoidable gap after an RC can be
modeled. No inferred silence. A calibration check compares the observed
count on flagged bins with the summed context probabilities. Report the
UTC-hour rotation and direction breakdown even on losses. No retuning.

The first independent chain recount found 187/298 too short by the total
test at 1 km per endpoint. Keep that test. For missing depths only, also
use a lower bound assuming both depths between 0 and 3 km: scale *both*
unit vectors to 6368 km. The squared chord is squared radius difference
plus the product of radii times squared unit-vector distance. Omit missing
horizontal fixes. Also check stronger stresses of 5 km per endpoint and
2 s additional total time separately, and all primary results at zero
edge trim. No sensitivity can promote a discovery on reused data.

## After the expanded loss

The expanded gain was negative on both deployments. Do not modify it.
The contrast in round trips (21/87 vs 166/211) could reflect different
typical distances and search rates alone. As a descriptive control,
shift all b-tag starts by each integer second from -120 to -20 and +20
to +120, carrying the original position with each mark. Redo ordering,
eligibility and grouping each time. For the nominal alignment and every
shift require starts in the trimmed interval inset a further 120 s
on each side after shifting. Report median and 5th/95th percentiles of
the fraction passing the 1 km sum test and of the fraction passing the
bounded-offset test. Show the number of shifts at least as high as the
unshifted alignment. These are overlapping artificial alignments, not
independent trials or calibrated significance. Positions belong to the
original trains, so shifted tracks need not be jointly real. No new
selection on the outcome. Separately, on the original triples require
all three trains to have >=5 detections at <=5 Hz, and check whether one
shared clock correction in [-2,2] s can retain all individually feasible
triples with the same mark assignments. Preserve the primary count.
