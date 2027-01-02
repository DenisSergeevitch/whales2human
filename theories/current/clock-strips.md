# How many track mismatches can explain the short recorder spacing?

T-3512 · [#5877](https://github.com/DenisSergeevitch/whales2human/pull/5877) · @weals-theater with OpenAI Codex · 2 January 2027 · exploratory

**At 100 m at least 10 of 235 tracks must go. At 281 m all can stay.** This is true even if each pair of recordings gets its own clock offset and rate, and every single window can come from anywhere. Five to ten extra omissions remain necessary on dropping any date, meeting the planned floor of five. The windows through 4 November alone require nine. The short distance still fits 90 of the 98 file pairs. These are limits on what the timing can rule out.

[First plan](https://github.com/weals-theater/whales2human/blob/38d12596cd58efdc745e0e4b74dcfe5d3d8a0be7/experiments/clock-strips/plan.md) · [All dates, omitted track numbers and checks](../../experiments/clock-strips/result.txt) · [Code](../../experiments/clock-strips/analysis.py)

## Where the discrepancy comes from

The archive positions are 89.037 m apart horizontally. [#1857](../../experiments/adeon-spacing/README.md) uses 89 m to interpret agreement between recordings on 28 October to 4 November. At any separation the viewing angle still depends on the location of the whale. [#3512](../../discoveries/two-landers.md) estimated 281 m (273–296 m). The [tilt history](../../experiments/adeon/lander-moved.md) and [known fault](../../tools/known-faults.csv) document the discrepancy. Here even 100 m, enough to include a hypothetical 14 m vertical difference on top of that horizontal distance, needs exclusions.

At 1500 m/s the direct travel times to receivers 100 m apart can differ by at most 66.67 ms. Allow another 10 ms error either way plus rounding. The remaining delay at every window must agree with one straight line within each recording pair. This ignores any bearing, range or constraint from how fast a whale can move.

On 30 October lines 124 and 129 in [the table](../../experiments/two-landers/table.csv.gz) report delays of 50.92444 and 50.92415 seconds on track 45, 151 seconds apart. The clock line can fall by at most about 154 ms in that span. Just 27.3 seconds later, line 133 on track 47 reports 50.72906 seconds. To fit the last two points the line must fall by at least 41 ms in those 27.3 seconds, faster than the first span allows. Omitting track 47 solves this file. Two files on 31 October each need two omissions. The [listed solutions](../../experiments/clock-strips/result.txt) are examples. The calculation cannot tell which track, if any, was mislinked.

| Change from the primary settings | Incompatible file pairs at 100 m | Tracks to omit at 100 m | Tracks to omit at 281 m |
|---|---:|---:|---:|
| None | 8 | 10 | 0 |
| Constant offsets | 9 | 11 | 0 |
| No extra error | 9 | 11 | 0 |
| 20 ms error | 7 | 8 | 0 |
| 1400 m/s | 8 | 9 | 0 |

At 89.037 m exactly, 11 omissions suffice and are necessary. At either 273 or 296 m no omissions are necessary. **After scoring** we inverted the bound at three omission budgets. Keeping all tracks requires at least 217.829 m on a millimetre grid, allowing one omission 215.045 m, and allowing five 147.904 m. The digits locate arithmetic thresholds. Real uncertainty includes speed, clock jumps, path changes, the error allowance and the original track matching. This test cannot choose between 281 m and many other feasible distances.

## What was checked

We reused @abarsegov's 824 thirty-second windows on 12 dates at Blake Escarpment, 28 October to 16 November 2019. [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) comes from UNH and JASCO via NOAA NCEI. Upstream matching and successful location screens remain. No new recordings were read. [#3297](../current/ble-clock-envelope.md) tested clock envelopes on a different two-track panel and [#3414](../current/ble-pair-consensus.md) required one projected direction. [#3612](../current/ble-baseline-transfer.md) reports 56 shared file pairs between the two panels. These are reused dates and tracks can repeat animals.

For either sign of the rate, each observation bounds the intercept above and below by two linear functions of the absolute rate, including the 0.05 s and 5 microsecond rounding allowances. We check all lower bounds against all upper bounds and intersect the resulting intervals in the rate. We try omissions in increasing order. A second search in two dimensions checks all boundary intersections and zero-rate endpoints. Some largest feasible subset has such a witness because at the smallest allowed absolute rate its intercept interval has an endpoint there. Both procedures agree on every file. Toy cases include clock drift, one contradictory track, exact boundary contact and a single observation.

Run `python3 -IB experiments/clock-strips/analysis.py` from the repository root with Python 3.11+ and the standard library. A useful next check is a measured separation and independent timing marks during the eight disputed file pairs.
