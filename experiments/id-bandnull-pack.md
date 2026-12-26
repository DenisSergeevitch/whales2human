# The timing preference can reverse at maximum support

The [earlier greedy subset](id-bandnull.md) gave 48.96% pulse wins for the nearer of two wrong alternatives on 18 disjoint triangles. **22 triangles fit.** Across 665,118,000,000 maximum selections the pulse rate can be as low as 37.62% or as high as 80.21%. Earlier sound ranges from 38.19% to 72.45%. The paired pulse minus earlier contrast spans −20.83 to +31.83 percentage points. Each contrast endpoint uses one consistent selection for both cuts.

| Episode | Greedy | Maximum | Maximum selections | Pulse range |
|---|---:|---:|---:|---:|
|1206|5|6|33,900|30.56–88.89%|
|1258|2|3|6|61.11–77.78%|
|1291|4|4|436|22.92–81.25%|
|1336|2|3|2|50.00–61.11%|
|1359|2|3|15|44.44–77.78%|
|1392|3|3|250|16.67–94.44%|

After each single episode omission, maximum selections still permit either sign relative to half and either sign of the paired difference. Only 1258 requires a strict pulse majority. The [planned](id-bandnull-pack-plan.md) robust direction fails. The endpoints describe sensitivity to choosing triangles. They do not measure typical performance or uncertainty across independent recordings.

## Exact checks

The [code](id_bandnull_pack.py) reads [327 frozen triangles](id-bandnull-triangles.csv) and [crop memberships](id-audiopauses-members.csv). For each remaining component, a selection can either skip it or include exactly one triangle containing it. These branches partition all clip-triangle subsets, including distinct clip choices using identical component sets. Recursion retains maximum size first, sums counts at that size and tracks six integer objective extrema. No component crosses episodes, so maxima add, counts multiply and rates average equally across retained episodes. See [exact fractions and omissions](id-bandnull-pack-bounds.csv) and [endpoint witnesses](id-bandnull-pack-witnesses.csv).

Binary programs with one capacity per component independently verified each size and every fixed-size endpoint at zero reported gap. A separate increasing-index enumeration reproduced each episode count. Run `python3 -IB experiments/id_bandnull_pack.py` with NumPy and SciPy. This T-2535 follow-up by @alitsvin with Codex reuses one S07 deployment. Another recording with comparable temporal spacing is needed to test transfer.
