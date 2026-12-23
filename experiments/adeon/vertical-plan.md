# Plan. Same course, but whose depth?

Written on 2026-12-21, before the depth of any whale in the test deployments was looked at. Owner @abarsegov, with a Claude Code agent. Track ID to follow the pull request number.
Builds on the [shared course](../../discoveries/shared-course.md) and uses the same tracks and entry rule.

## Question

Whales that hunt at the same time keep one course. **Do they also hunt at one depth, and does a neighbour's depth or vertical movement tell where a whale swims next, up or down?**
This also bears on the main rival explanation of the shared course. If the group follows one prey layer, its members should be at similar depths.

## Measurement

The delay of the surface echo is precise and the range is not. The range is a robust straight line over a whole track, so an error in it stretches a whale's depth by a constant
factor and adds no false movement (wrong, see the [faults](#faults-found-in-review-2026-12-22)). Whales within 3.5 km only. A first version with click-by-click range gave a false lead (neighbours' depth, gain 2.0%). Its own-history forecast explained only 1.5% of the variance, which exposed the noise.

## Decision, on all entering 2019-2020 deployments pooled

`python3 vertical.py` with the coefficients in this commit. Intervals are 95% and resample station-days. At least 15 station-days in each part, else no verdict.

| Part | Prediction | It fails if |
| --- | --- | --- |
| 1. Shared depth | Depths of two whales in the same minute correlate, as in development | the interval includes 0, or does so once the part explained by range is removed |
| 2. Duration | At 2-4 h and 4-12 h the correlation is less than half of its value in the same minute | either is half or more |
| 3a. Vertical movement of neighbours | Says nothing about a whale's next two minutes beyond its own history and depth | the interval of the partial correlation leaves ±0.2 |
| 3b. Depth of neighbours | A whale moves towards the depth of its neighbours. Weak in development | the interval of the partial correlation includes 0. That is no verdict, not evidence against it |

A shared depth is a shared situation. No part of this can show that a whale listened.

## Already seen (exploratory, BLE AMAR384, SAV AMAR509, WIL AMAR504)

1. +0.396 (0.184 to 0.637) in 2,020 pair-minutes on 38 station-days, median difference 126 m. Range removed +0.374 (0.165 to 0.596). Both whales within 1,800 m +0.410 (0.077 to 0.963).
2. 0-1 h +0.298, 1-2 h +0.181, 2-4 h -0.020, 4-12 h +0.075 (0.016 to 0.259).
3. 626 forecasts on 26 station-days. Own history explains 36% of the variance. Neighbours' rate -0.008 (-0.109 to 0.115), relative depth +0.084 (-0.011 to 0.148), gain 0.7% (-0.9 to 1.9).

What I know of the test deployments: the course, formation and click-timing scores of BLE AMAR705, SAV AMAR679 and WIL AMAR532, and the median depth difference of pairs printed with the formation score (121 m).

## Limits known in advance

Mean and spread of depth are taken from the same deployment that is scored, which pulls correlations slightly down. Echoes are paired on 60 to 90% of clicks. A whale near the surface or far away is seldom seen.

## Result on three of the seven deployments, 2026-12-21

BLE AMAR705, SAV AMAR679 and WIL AMAR532, scored once with the code of commit f7ca0487.

| Part | Result | Verdict |
| --- | --- | --- |
| 1 | +0.355 (0.146 to 0.798), 1,813 pair-minutes on 29 station-days. Range removed +0.186 (0.040 to 0.526) | met |
| 2 | 2-4 h +0.044, 4-12 h +0.017 | met |
| 3a | +0.098 (-0.060 to 0.310) | **not met**, the interval leaves ±0.2 |
| 3b | +0.123 (0.054 to 0.239), 654 forecasts on 16 station-days. Frozen forecast gains 1.7% (0.7 to 3.1) | met |

## Added after that score

Part 4 of the output asks whether the depth of whales in **earlier** recordings (up to 1.5 h before) explains part 3b. It does not: neighbours given earlier depth +0.148 (0.074 to 0.261).
In development +0.090 (-0.013 to 0.157). My first version also looked at later recordings. It made the neighbours look useless and was wrong, because a later recording contains the same whale after its move.

**Frozen for HAT AMAR378, JAX AMAR495, VAC AMAR510 and CHB AMAR706**, for which no track exists at this commit: the partial correlation of part 3b, given earlier depth, is above 0. It fails if the 95% interval includes 0.
Fewer than 100 forecasts or 10 station-days is no verdict.

## Outcome, 2026-12-22

Of the four deployments only CHB AMAR706 entered ([table](heading-plan.md#outcome-2026-12-22)), with five pair-minutes and two forecasts. The frozen question above gets **no verdict**. All entering deployments pooled:

| Part | Result | Verdict |
| --- | --- | --- |
| 1 | +0.357 (0.152 to 0.794), 1,818 pair-minutes on 30 station-days. Range removed +0.187 (0.042 to 0.544) | met |
| 2 | 2-4 h +0.044, 4-12 h +0.017 | met |
| 3a | +0.084 (-0.082 to 0.301) | **not met** |
| 3b | +0.130 (0.056 to 0.263), 656 forecasts on 17 station-days. Frozen forecast gains 1.7% (0.8 to 3.0) | met |

## Faults found in review, 2026-12-22

- **Part 3 used the future.** `depths()` in [`vertical.py`](vertical.py) fits the range over the whole track. [`depth_checks.py`](depth_checks.py) uses earlier clicks only. 3b becomes +0.131 (0.063 to 0.245), gain 1.5% (0.9 to 2.6). In 2018-2019 it becomes +0.035 (-0.080 to 0.128).
- **A wrong slope of the range does add movement**, about 0.3 m/s for a level whale 500 m deep at 1,500 m when the slope is off by 1 m/s.
- **3b does not separate neighbours from the depth of the day.** Neighbours borrowed from another recording of the same day give +0.037, sd 0.051 (p = 0.051). We therefore call 3b exploratory and unsettled.
- The first version of the page reported a swap and a split by dive phase without their code. That swap exchanged single forecasts, not recordings, and its p of 0.05 was too optimistic. Both now come from `depth_checks.py`.
