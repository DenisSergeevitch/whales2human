# The same five clicks must fit together

[Plan](id-jointpath-all-plan.md) · [Code](id-jointpath-all.py) · [Counts and span bounds](id-jointpath-all.csv)

This exploratory check follows the [separate click positions](id-bandnull-jointpath-ordinal.md). Each of the 21 linked codas has five marks on each tag. Using all five at once leaves both role assignments possible on each run. In the ten-event run, however, the reversed assignment requires **at least 43.97 m** of variation in horizontal separation. The listed assignment fits within **1.50 m**. The quantity is the maximum separation minus the minimum, not a measured swimming distance.

| Events | Listed path patterns fitting | Reversed patterns fitting | Listed minimum span (m) | Reversed minimum span (m) |
|---|---:|---:|---:|---:|
| 8 | 256/256 | 256/256 | <0.001 | <0.001 |
| 10 | 512/1,024 | 63/1,024 | 1.495–1.498 | 43.971–43.974 |
| 3 | 8/8 | 5/8 | <0.001 | <0.001 |

## Calculation

Keep the [variable-distance assumptions](id-bandnull-jointpath.md), including 1 ms error for each arrival difference. The offset is constant over a run. Within a coda, all five clicks use one horizontal separation and one choice of direct or reflected own path. The far path is direct. On each tag we add the preceding intervals to the first mark and read depth at each resulting time. Depth may change within a coda.

For a fixed path, write the allowable slant distance at click i as [y+aᵢ, y+bᵢ], where y is the signed clock correction in metres and the constants include the observed timing, reflection term and tolerance. The upper endpoint must reach the vertical difference dᵢ. Squared horizontal separation must lie between max(0,y+aᵢ)² − dᵢ² and (y+bᵢ)² − dᵢ² and be nonnegative. Every active lower bound must fit beneath every upper bound. The common quadratic term cancels, leaving linear inequalities in y. Intersect them using exact fractions for the recorded values. Intersect again across codas and verify an interior point or singleton for each passing pattern. Pattern counts have no probability interpretation.

After feasibility, subdivide the offset interval to bracket the minimum span. The lower bound allows different offsets inside each cell for individual clicks. At a fixed midpoint the intervals give a constructive upper bound. Recheck all marks in the chosen solution against unsquared travel distances. These span bounds use floating point with outward padding and are reported to the millimetre. A separate check subdividing the horizontal range instead of clock offset rejected spans of 1.49 and 43.97 m respectively in the ten-event run.

The [drift sensitivity](id-bandcopy-jointpath-drift.md) uses first clicks alone. Its result and the five-click result use different assumptions. A real animal can move during a coda. A reflection can change or disappear. Errors in the same recorded intervals can accumulate across clicks. There are no independent range measurements or caller labels here.

## Replay

Run the [variable-distance replay](id-bandnull-jointpath.md) first or use its archived witness CSV for event keys. With the same S19A and S06 inputs and SciPy, run `python3 -IB experiments/id-jointpath-all.py "$INPUTS"`. No estimated distances, reflection decisions or timing residuals from that CSV enter the calculation.
