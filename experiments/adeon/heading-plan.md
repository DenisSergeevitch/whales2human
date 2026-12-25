# Plan. Does a whale's neighbour reveal where that whale will go next?

Written on 2026-12-21, before any whale track of the test deployments existed. Owner @abarsegov, with a Claude Code agent.
Track ID to follow the pull request number. Separate from the click-timing study that shares [`lander.py`](lander.py),
[`scan.py`](scan.py) and three helper functions in [`neighbours.py`](neighbours.py).

## Question

Foraging sperm whales click hundreds of metres apart in the dark. **Do whales that click at the same time travel the same way at depth,
and does the movement of the others forecast a whale's next two minutes better than its own recent movement does?**

The acoustic input is the bearing of ordinary clicks. The predictor is the movement of the neighbours in the previous four minutes. The outcome is the
recipient's sideways movement in the next two.

## Why a rival explanation matters more than the score

A shared heading is a shared situation. It can come from a travel decision taken long before, from one prey layer, or from a current.
A positive forecast here says that neighbours carry information about a whale's next move. **It does not say that the whale listened.**
Two parts of the test separate these cases:

- A current of this region would last for days and be stronger near the surface. A group's heading would fade within hours and need not.
- If whales copied each other's turns while hunting, changes of heading within a recording would be correlated at some lag. Part 4 looks for that.

## Measurement

Range from one lander is noisy and bearing is not. Only the sideways speed is used, bearing rate times horizontal range, in 30 s windows.
A common velocity then has a signature that a rotating or tilting lander cannot copy. Whales on the same side of the lander drift the same way round,
whales on opposite sides drift opposite ways round, whales at right angles are unrelated.
Whales must overlap by 20 s, lie 5 degrees apart, and not repeat each other's clicks at a constant lag (two echo paths of one whale).

## Recordings

[ADEON](https://doi.org/10.25921/0ysj-0c90) four-channel seafloor landers. Development: BLE AMAR384, SAV AMAR509, WIL AMAR504 (2018-2019).
Test: BLE AMAR705, SAV AMAR679, WIL AMAR532, HAT AMAR378, CHB AMAR706, JAX AMAR495, VAC AMAR510 (2019-2020). Their hours are being
selected by click counts in 45 s samples while I write this. No bearing, track or movement from them has been seen.
[#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060) by @rskvazh asked on 26 other-purpose files whether a bearing track bends after a neighbour
accelerates or pauses. 15 of its files fall in this test. Its published table lists per-date bending rates, not headings, and gave no input here.

A deployment enters if at least 90% of loud clicks lie on the calibration ellipsoid, the median echo-delay error is below 40 ms and it has one eligible pair.

## Decision, on all entering test deployments pooled

`python3 heading.py` with the coefficients in this commit. Intervals resample station-days.

| Part | Prediction | It fails if |
| --- | --- | --- |
| 1. Common velocity | Positive, as in development | the 95% interval includes 0, or whales on opposite sides do not have a negative mean product |
| 2. Forecast | Neighbours reduce the squared error of the own-history forecast, coefficients fixed | the 95% interval of the gain includes 0, or decoy neighbours from another day do as well |
| 3. Duration | Present at 0-1.5 h, gone at 4-12 h | 0-1.5 h includes 0. The current explanation stays open if the interval at 24-48 h reaches the value of part 1 |
| 4. Turn copying | None | the interval at 30-120 s leaves ±0.05 m²/s² |

Parts 1 and 2 are the claims. Each is reported whatever the other gives. Fewer than 300 forecasts or 15 station-days in part 2 is no verdict.
The result is also given without the largest station-day, per site, and without the 15 files of #1060.

## Already seen (exploratory)

Development: 1,211 files, 2,275 whales, 3,559 pair-windows on 39 station-days. Common velocity +0.166 m²/s² per component (0.093 to 0.269), a group
speed of 0.58 m/s rms. Same side +0.128, across -0.012, opposite -0.268. Positive on 30 of 39 station-days.
Below 300 m +0.207, above 300 m +0.067.
Forecast: squared error down by 5.1% (0.7 to 9.1) with fitted coefficients, decoys 0.2% (-0.5 to 1.1). Between recordings +0.107 at 0-1.5 h, +0.056 at
1.5-4 h, -0.021 at 4-12 h, -0.061 (-0.155 to 0.046) at 24-48 h. Turn copying +0.003 (-0.003 to 0.008).

I tried 60 s and 30 s windows, and range-derived speed. The latter was too noisy to use (radial scatter 1.4 to 4 m/s). I chose the four-minute history and two-minute
horizon once, from the length of the files, and did not tune them.

## Limits known in advance

One lander sees whales within about 3 km for minutes. "Own history" is at most four minutes, so a longer history could absorb the gain.
Whales in different recordings may be the same animal. Only part 1, within one recording, is certain to compare different animals.

## Changes after the freeze

- 2026-12-21, before any test score. `detect()` in [`lander.py`](lander.py) crashed on 11 of 1,784 files of BLE AMAR705 whose last click lay within 4.5 ms of the
  end of the file. The bound is now correct. Other files give the same clicks as before.
- 2026-12-21, **after I had seen the result of BLE AMAR705 alone**, before pooling and before any other test deployment was scored. The old and the
  new lander of a site recorded side by side for days: until 2019-11-16 at BLE, 10-26 at SAV, 10-24 at WIL, 10-23 at HAT. Those test dates hold whales already in the
  development data, so they are not independent. They are now dropped (`START` in [`neighbours.py`](neighbours.py)). The heaviest date of BLE AMAR705,
  2019-10-31, was one of them. The earlier result, with these dates, is kept in the report.

## A second question, frozen on 2026-12-21 for the four unread deployments

Rival: the group set off in some direction long ago, and every whale just keeps going. Then the course of the group in **earlier** recordings should
make the present neighbours useless. [`earlier.py`](earlier.py) adds that course (same site, up to 1.5 h before) to the forecast. Its coefficients come from 2018-2019 only.

- **Prediction for HAT AMAR378, JAX AMAR495, VAC AMAR510 and CHB AMAR706:** the partial correlation of the neighbours' movement with a whale's next two minutes, given its own
  movement and the earlier course, is above 0. It fails if the 95% interval includes 0. Fewer than 100 forecasts or 10 station-days is no verdict.
- **State of the data:** at this commit these four have hours selected by click counts, and part of the click tables of JAX. No bearing, track or movement exists.
- **Already seen**, so exploratory: 2018-2019 gives +0.147 (0.065 to 0.244). BLE AMAR705, SAV AMAR679 and WIL AMAR532 give +0.183 (0.068 to 0.281).
- **A trap I fell into first.** A window of 1.5 h before *and after* the forecast made the neighbours look useless in 2019-2020. The later recordings contain the same whale
  after its move. Only earlier recordings are fair.

## Outcome, 2026-12-22

| Deployment | On the ellipsoid | Echo-delay error | Enters |
| --- | --- | --- | --- |
| BLE AMAR705 | 98.9% | 19 ms | yes |
| SAV AMAR679 | 98.0% | 28 ms | yes |
| WIL AMAR532 | 94.9% | 17 ms | yes |
| CHB AMAR706 | 96.3% | 7 ms, from three files | yes by the letter. Two estimates of the vertical disagree by 90 degrees, which the rule does not check |
| VAC AMAR510 | 83.4% | 12 ms | no |
| HAT AMAR378 | 71.8% | none | no |
| JAX AMAR495 | 92.9% | none, no whale with 100 surface echoes | no |

Parts 1 to 4 are met. In part 3 the interval at 24-48 h ends at 0.163, below the 0.173 of part 1, by a small margin. The second question got **no verdict**: the four deployments gave no forecast with both neighbours and an earlier recording.
[Results and weak points](../../discoveries/shared-course.md).

## Fault found after scoring, 2026-12-22

The forecast of part 2 was not blind to the future. Bearings are running medians of 15 clicks and reach a few seconds past the forecast time. The range uses 60 s on both sides of a window.
[`strict.py`](strict.py) removes both. Gain 4.8% (-0.3 to 8.2) instead of 7.3% (3.1 to 9.7). **Under the rule of part 2 that is a miss, so part 2 counts as not confirmed.** Parts 1, 3 and 4 contain no forecast.

The plan counted 15 files of #1060 on the test landers. Only three of them became recordings of this test. The others lie in hours our screen did not choose, hold no whale we could follow, or fall on the dropped side-by-side days.
