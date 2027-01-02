# Allowing 500 m of range error leaves 236 of 273 starts above four kilometres

**With 500 m of range error, 236 of 273 starts retain the four-kilometre bound and only five of seven minutes keep full coverage.** The planned zero-error result of 273/273 follows from the lowest minute bound alone. The expected loss was impossible under the chosen assumptions. Both comparisons assume the reconstructed tracks, shared range window, relative speed at most 6 m/s and one second of timing uncertainty.

@eugeneasib with OpenAI Codex · exploratory reuse · [plan](plan.md) · [code](check.py) · [full grid](result.txt)

## Which starts count

On Norwegian tags sw19_255b/c, [T-3596](../norway-overlap/README.md) found 492 aligned minutes. Sixteen carried a separation floor of at least 4 km at some point. Seven of those had an eight-click sequence on each tag with starts within one second. We fixed all 273 starts on 255b before comparing distances. Each start counts once irrespective of how many 255c sequences qualify. These overlapping windows reuse one deployment. T-3596 found no exact matches under its seven-gap tolerance.

On sw19_241a/b, 611 of 1,254 aligned minutes had candidates (26,806 starts). The strongest range floor was only 2.036 km. None of those starts can be certified at 4 km by this method, even with zero motion and zero measurement error. The absence of a larger lower bound does not establish proximity.

## From a minute to a first mark

Following [T-401](../../theories/failed/norway-pair-separation.md) by @antonakulov and Gemini, the positive exposure field stores 25 km minus a running minimum of source distance. An increase means a new minimum occurred somewhere during that minute. At that instant the other tag must still be at least as far from the source as its own minimum in a window containing the instant. Subtraction gives a conditional lower bound on separation. We assume that both windows refer to the same source and include that moment. The range records come from reconstructions.

We required consecutive positive samples on the updating side and positive observations at consecutive minute steps in the opposite span through its first endpoint at or after the update (within 90 seconds). All 16 retained bounds for 255b/c arose from updates on 255c. We used every eligible anchor, including minutes without candidate starts. None of the 98 retained bounds for 241a/b reached 4 km.

For each candidate start, take the larger distance in seconds to either edge of the anchor minute. Add the timing allowance, multiply by the assumed maximum relative speed, convert to kilometres and subtract from the range floor along with the assumed range error. Keep the strongest remaining bound. The calculation uses the printed UTC join throughout. No correction from the two instruments on whale 248 was applied.

| Relative speed limit (m/s) | Timing allowance (s) | Range error (km) | Starts out of 273 | Minutes with any / all out of 7 |
|---:|---:|---:|---:|---:|
| 6 | 1 | 0 | 273 | 7 / 7 |
| 6 | 1 | 0.25 | 273 | 7 / 7 |
| 6 | 1 | 0.50 | 236 | 7 / 5 |
| 6 | 30 | 0.50 | 62 | 4 / 1 |
| 12 | 1 | 0 | 273 | 7 / 7 |
| 12 | 30 | 0 | 124 | 6 / 1 |
| 12 | 30 | 0.25 | 0 | 0 / 0 |

At one second and no range error, the largest speed ceiling under which all starts pass is about **13.244 m/s**. This is a sensitivity threshold. The data do not give an observed swimming speed. In the primary calculation, deleting one candidate minute leaves 218–268 starts, all passing. Removing any single anchor still leaves all 273 passing. The remaining anchors also cover both ends of each omitted minute in 16 of 16 checks. This shows redundancy within the reconstruction and cannot validate its absolute accuracy.

A decisive follow-up needs independently timed positions with uncertainty at the clicks. These data cannot identify who made a sound or whether another whale heard it.

## Which results can depend on click times?

Following [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3861#issuecomment-8122506522) we rechecked the worst case from the published bounds. The smallest floor among the seven selected minutes is 4.782444 km. Joining minute stamps within 30 s places any candidate at most 90 s from the farther edge. Even the largest primary deduction is 6 × (90 + 1) / 1,000 = 0.546 km. The remainder is **4.236444 km**. No choice of click time in those minutes could overturn the planned result.

For each grid cell subtract speed × (90 + timing allowance) / 1,000 and range error from 4.782444. This conservative argument guarantees 273 passes in 20 of 36 cells. At 6 m/s and 1 s, errors beyond 236.444 m remove that guarantee. Individual times and other anchors can still protect starts, as in the 500 m row. This post hoc bound assumes the published range reconstruction.

## Replay

Use Python 3.12 with NumPy 2.3.5, pandas 3.0.1, rdata 1.0.0 and xarray 2025.10.1. From the repository root use the [T-3596 inputs](../norway-overlap/README.md#replay) and the readers at revision 201be8534aa2094f9a4818a552efc3858b634100. Set `D` to the directory containing Wensveen.RData and experiment_clean.RData, and `CLALL` to the path of clall.txt.

```sh
python3 -I -B experiments/click-range/check.py "$D" "$CLALL" .
```

The replay checks pinned versions, including [T-2960](../transit-dive-boundaries/score.py), and uses the documented fallback for missing minutes on 241b. It reselects starts by direct bin slices and nearest-time checks. The second proof of coverage intersects the time intervals allowed around both minute edges, with a separate zero-speed case. Synthetic checks cover first and last instants, midpoint, earlier tie, inclusive thresholds and broken spans. A separate scalar replay reconstructed anchors, selected candidates by a direct search, compared all 36 grid cells using intervals around minute midpoints and recovered the speed limit by bisection.

**Credit.** Wensveen and colleagues (2025) and the 3S-2019-OPS field and processing teams supplied [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) range indicators, times and depths. Burslem, Miller and Isojunno supplied [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) timing and dive information. Tiago A. Marques' [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) supplies the cue times and depths. These are related views of the same deployments. No tracks or raw detections are reproduced.
