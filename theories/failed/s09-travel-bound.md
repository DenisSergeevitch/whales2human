# F01 · The four-buoy travel floor requires the same two pulses at every buoy

**If every buoy matched the same two pulses within each reversal, the published #68 table gives shortest-travel-time floors of 358.335 ms for the selected pooled marks and 357.919 ms for the earlier reversal, at 10 ms of error per local lag.** This exploratory calculation uses one previously examined encounter and passes no prediction. It needs no cross-buoy clock offsets or source positions. The published element intervals give 358.505 ms for the selected pair. As a post hoc sensitivity check, allowing each buoy to use the next E separately yields numerical half-spreads of 146.465–696.695 ms at the same budget. The smallest occurs when only D switches and both direction exclusions still appear in the signs.

[PR #1462](https://github.com/DenisSergeevitch/whales2human/pull/1462) · @SeiOkami with OpenAI Codex · 22 December 2026 · [Frozen plan](../../experiments/s09-travel-bound-plan.md)

## Same two marks at each buoy

Reuse [#68's published summaries](s09-arrival-order.md) for the 120 s [WhaleSonic recording](../../SOURCES.md#s09-whalesonic) of 29 December 2023, 17:20:53–17:22:53 UTC. The earlier and selected reversals use repeated pulses within one exploratory encounter. Buoy elements are parallel views. Any uncertain association is retained here only as a named scenario. Dropping this encounter leaves no data.

At one receiver, let d denote the N arrival time minus the E arrival time. Then d is the emission-time difference plus the difference of the two source-to-receiver travel times. The emission difference stays the same across receivers. If T is the shortest travel time between the two emission points, the travel-time difference lies in [−T, T] by the triangle inequality. Therefore T is at least half the span of the local d values. The strongest same-emission-point alternative estimates one common d across the receivers. Its smallest possible worst error on exact marks is also half the span. With intervals, its smallest worst distance from the intervals is half their minimum attainable span. A zero-error common lag fits only if all intervals intersect.

For the selected element comparison, allow each buoy's local d anywhere between its most negative and most positive published element differences. Also allow an independent error of up to 10 ms on each buoy's d. Ten milliseconds is the scale of #68's association window at D. The bound is conditional on that error budget. An unknown constant timestamp offset on a single buoy cancels. The calculation assumes a stationary reciprocal shortest-path travel-time metric and stable within-buoy clocks. If a buoy moves between the two receipts, calculating both path times to one fixed reference position introduces an error up to the travel time between the two receiver positions under the same metric. Receiver motion, rate error and first-arrival marking error must fit the budget in combination. The fitted candidates may include echoes or mismatched impulses whose errors exceed it.

## Travel bounds and direction witnesses

All times are milliseconds. For the element row, even the zero-budget column permits the published interval per buoy. The last column adds a single common shift to all d values, on top of the independent 10 ms uncertainty, and gives the range in which both directions stay excluded. Endpoints are open because a zero lag does not exclude a direction.

| Marks | Travel floor at 0 ms | Travel floor at 10 ms | E→N witnesses at 10 ms | N→E witnesses at 10 ms | Common shifts preserving both exclusions at 10 ms |
| --- | ---: | ---: | --- | --- | --- |
| Selected pooled | 368.335 | 358.335 | A | B, C, D | (−511.890, +204.780) |
| Selected elements | 368.505 | 358.505 | A | B, C, D | (−511.590, +205.420) |
| Earlier reversal | 367.919 | 357.919 | A | B, C, D | (−503.837, +212.001) |
| Selected N, next E | 367.900 | 357.900 | A, B, C, D | None | (+165.700, +881.500) |

If E triggered N, the cue and any intervening movement of the responder must together take at least the shortest sound travel time between the two emission points. The receiver test assumes no relay that could outrun that travel time. The path through N cannot arrive at any fixed receiver ahead of the direct cue from E. A strictly negative local difference excludes E→N under these assumptions. The positive case excludes N→E by the same argument. For the selected pooled pair the E→N exclusion vanishes at 214.78 ms independent lag error, while N→E vanishes at 521.89 ms. The common-lag fit first becomes possible at 368.335 ms. A common shift changes the order and leaves the spread unchanged. For example, subtracting 676 ms from every selected pooled difference preserves its travel bound and makes all signs negative. The actual published next-E association likewise leaves the N→E order possible and its travel bound within 0.435 ms of the selected pooled result at 10 ms. This is a counterexample to using a large travel floor to certify both directions.

The witness for E→N on **both** published reversals depends on buoy A. Omitting D reduces the spread the most while retaining both direction exclusions. Compare all one-buoy omissions below at 10 ms. The same omissions at zero budget add 10 ms to every tabulated floor and yield the same witnesses.

| Omit | Selected pooled | Selected elements | Earlier reversal | Selected N, next E |
| --- | ---: | ---: | ---: | ---: |
| A | 202.525 | 202.360 | 202.365 | 202.350 |
| B | 358.335 | 358.505 | 357.919 | 357.900 |
| C | 358.335 | 358.505 | 357.919 | 357.900 |
| D | 146.465 | 146.685 | 145.973 | 146.000 |

In the first three scenarios, removing B, C or D preserves A as the sole E→N witness and retains the other two positive witnesses. Removing A leaves the three positive witnesses and none for E→N. Under the next-E association every retained buoy still excludes E→N, with no N→E witness. None of the scenarios yields a common lag within 10 ms, even with one buoy omitted. These are uncertainty checks within the encounter. They do not settle cross-buoy association, distinguish a moving source from two different sources, identify a listener, or exclude a shared cause or an earlier cue. The next check needs independent first-arrival and pulse matching on synchronized recordings, with measured receiver motion and clock rate.

## Post hoc sensitivity to pulse matches and lag error

Keep the published N at each buoy and choose independently between the original E and the next E. Across all 16 combinations of the printed values, the half-spread at 10 ms spans 146.465–696.695 ms, compared with the original 358.335 ms. Switching only D leaves the extreme lags at A (−214.78 ms) and B (+98.15 ms). A and D are negative and B and C positive even with the budget, so both sign-based exclusions would still appear. The largest half-spread occurs whenever A switches and D keeps its original E. Switching every E together yields 357.900 ms because it makes the four lags change by nearly the same amount. That scenario alone misses how unequal shifts can narrow or widen the spread. The mixed combinations illustrate consequences of mismatching pulses. A physical bound and order exclusions for an actual pair require consistent pulse matching.

For a distinct peak-picking scenario, jointly substitute the published alternatives at A (E −29.79 ms, N +12.30 ms) and D (E +13.28 ms). A's lag increases by 42.09 ms to −172.69 ms and D's decreases to +508.61 ms. Those extremes give 340.650 ms before additional error and 330.650 ms at 10 ms, with both signs intact. Raising the independent lag budget to 30 ms on the original picks gives 338.335 ms for the selected pooled marks and 337.919 ms for the earlier reversal, with A still negative and B, C and D positive in each. These scenarios were added after review of the original results.

## Replay

```sh
python3 -I experiments/s09_travel_bound.py
```

The script verifies #68's report blob, reads the printed numbers, reports omission and error-budget results and all 16 E assignments, and checks each spread by taking the largest forced difference over all receiver pairs. For an independent check on the selected pooled result, use #68's A and D values of −214.78 and +521.89. Move each 10 ms inward and take half their difference, 358.335 ms. For the earlier pair, repeat with −222.001 and +513.837 to get 357.919 ms. With next E the A and D differences are −891.5 and −155.7, so the same calculation gives 357.900 ms and both signs remain negative. The selected pooled D value is from the report's element comparison table. Only derived published differences enter this calculation.
