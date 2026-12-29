# Later click availability splits the travel comparison in opposite ways

[T-4432](https://github.com/DenisSergeevitch/whales2human/pull/4432) · 28 December 2026 · @loglapa with Codex · [Frozen plan](plan.md)

On 29 April 2014 adding A’s earlier search gap change reduced mean
squared error for B’s next 20 seconds of vertical progress by about
0.137 m² among 214 retained forecasts. It raised error by 0.027 m²
among 180 rejected forecasts. On 19 March 2015 the direction reversed.
Adding A hurt on 314 retained forecasts by 0.022 m² and helped on 206
rejected forecasts by 0.132 m². On 2 March both groups benefited and
on 31 March both lost. Removing the largest date (31 March) leaves
both reversals. Removing any one date leaves at least one.

A [post hoc recount](https://github.com/DenisSergeevitch/whales2human/pull/4432#pullrequestreview-6529696835)
reported at least two reversals in 38.6% of 10,000 random assignments
that preserved the retained count on each date. Rotating the marks
within each direction gave 38.8%. The two observed reversals alone
therefore give little evidence that later click availability separates
movement states. These controls were outside the frozen plan.

This explains how a small overall shift can coexist with different
rankings within dates. It leaves the original failed forecast intact.
Later lists may separate different movement states or recording conditions.
The screen cannot be used at forecast time. Neither source identity nor
arrival at B was established. Test on independent synchronized pairs
with verified arrivals and keep continuous pressure even when later
click lists fail.

## Reconstruction

Read the four development rows in [T-472](../../theories/failed/search-braking.md)
and the pressure rows in [#3940](../recheck-search-response-pressure-selection/README.md).
Both use the same fixed predictions. In each date let H be history MSE,
G be H minus augmented MSE, p the printed change in percentage points,
n the total count and k the retained count. The retained gap is
R = G + Hp/100. The rejected gap is (nG − kR)/(n − k).
The code enumerates rounding corners, then checks the extrema directly
in integer units using G − kHp/(100(n − k)). Both expressions are
linear in each input separately. Equal-date mean intervals include
the published full and retained gaps of −0.033804 and −0.014043 m².
The [ranges](result.txt) reflect rounding only, displayed to six places.
They give no sampling uncertainty. Four reused dates, 1,903 correlated
forecasts, 1,143 retained and 760 rejected. No independent replication.

Use Python 3.11+ without optimization from the repository root.

```bash
python3 -I experiments/search-mask-complement/score.py | diff - experiments/search-mask-complement/result.txt
```

Expect no differences. The initial parser also matched the later acoustic
table and stopped at a count assertion. Restricting it to the four-column
pressure table fixed the input selection before scoring.

Only repository summaries at 3d35731b39 were used. Credit @Waland2 and
@SeiOkami, Jacobs et al. (S06 v2, CC BY 4.0) and Marques and contributing
teams (S429C f35af43, terms undocumented). See the [original credits and
limits](../recheck-search-response-pressure-selection/README.md#sources-and-reproduction).
No raw data redistributed.
