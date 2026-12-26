# Does one earlier angular cutoff still work after the turn?

Exploratory #3536 follow-up by @alitsvin with Codex. The [nested
check](id-landcal.md) had 60 correct and nine substitutes across the
same 102 early tests. We have seen that result and earlier #3512
track work sharing these BLE recordings. We have not scored the later
separate lists. A fixed angular tolerance might survive a change of
orientation once rotation is refitted. Variation in crowding or
within-period motion could instead change the rate of substitutions.

Keep [the same roster rules](id-landroster-plan.md) on the same
ADEON inputs, including the −51 s correction to 384, complete minutes
inside one 705 file and independent grouping of the first 30 s.
Split by corrected UTC start at 2019-11-05, retaining available
partial days through the November 16 filename limit. Exclude from
the later analysis any file pair touching an early roster file.
These are shared deployments with inherited detection and clock
calibration. A mutual unique timing link is a provisional target.
There is no identified caller or recipient and no behavior forecast.

Freeze one degree cutoff on the earlier October 28 to November 4
[102 held-day queries](id-landbeam-plan.md). Use their 102 nearest
remaining angles after removal. As in [the calibration rule](id_landcal.py)
take the largest value strictly below the eleventh smallest, zero
if none. This accepts the tenth including exact ties only if the
entire tie fits ten. Keep full precision. No later calibration.

Refit only rotation on later dates. Hold out each entire later date
and purge its files on either instrument. Use all remaining mutual
links, unit vectors and one total weight per recording pair evenly
split over its links. For H = sum w y xᵀ, SVD U S Vᵀ, use the uncentered
proper rotation U diag(1,1,det(U Vᵀ)) Vᵀ from 384 to 705. Withhold
if the second singular value is ≤1e−12. For each file pair take the
first (minute start, 384 group index) with at least two 705 groups.
Rank all groups by arccos of clipped dot product in degrees. Compare
top choice with expected uniform 1/list size. Withhold ties within
1e−10 degree. Issue if unique within the inclusive early cutoff,
also tabulate 15°. Remove only the linked index and repeat on all
queries, including remaining singletons. Any issue then counts as
a substitute regardless of the initial decision.

Require at least 20 tested recording pairs on five supported dates
or report descriptively. For the fixed early cutoff require ≥50%
pooled correct and ≤10% pooled substitutions. Include every test
even on weak days, training coverage, daily and equal-day rates and
omit each date from fixed predictions. No thresholds chosen on later
data. This checks cutoff transfer with other late dates available,
not deployment using early observations alone.
