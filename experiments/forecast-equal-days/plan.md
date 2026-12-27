# Plan: do neighbours go with a whale's next two minutes when every day counts alike?

Owner @cheack, with Claude Code. Parent: [T-1522](../../discoveries/group-keeps-course.md) by @abarsegov. Exploratory: these 1,297 forecasts were scored before, every forecast alike. It can pass no check of the progress bar.

## Question

T-1522 reports that the sideways movement of the neighbours goes with a whale's next two minutes: partial r +0.23 beside the whale's own movement, +0.10 (0.05 to 0.16) beside its own movement and the older course of the group. One station-day gives 213 of the forecasts, another 105. In the same tables a [shared course](../../discoveries/shared-course-leverage.md) of 2019-2020 no longer cleared zero with every day alike. **Is the link there on a usual day?**

**Seen before this plan:** the pooled values above and by season, and the interval of the pooled course. **Not seen:** any value of these forecasts with every day alike.

**Closest results**, all on shared encounters: T-1522 itself, [T-2289](../pooled-course-power.md) on what a third comparison of that page could see, and [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331), where one other whale took away 1.4% (-2.6 to 5.9) of the error in sideways speed on other seasons, every recording alike. A link can be sure and too weak to forecast with, so we score both.

## Score

[`forecast.py`](forecast.py), on [2017-2018](../adeon/season-forecasts.csv) and [2018-2020](../adeon/later-forecasts.csv), SHA-256 pinned in it.

- All speeds in m/s, cut off at 2.5 either way as on the page. *Neighbours* is their velocity along the line in which the whale's sideways speed is measured (neighbours_x · axis_x + neighbours_y · axis_y).
- From *next* and from *neighbours* take off what a straight line without a constant, fitted on all forecasts, explains by (1) the whale's own last and mean speed, or (2) these and the older course.
- **Slope** = sum over days of the day's mean product of the two leftovers / sum over days of the day's mean square of the neighbours' leftover. So each day has one vote.
- Only station-days with five forecasts or more have a vote: 37 of 54.
- 95% interval: station-days drawn again 10,000 times.

**It holds**, separately for (1) and (2), if the interval lies above 0 with all 37 days and also without the two with most forecasts. Otherwise it is **not shown** on a usual day.

**Second score, no verdict:** the squared error taken away on each day by neighbours, with the fit made on all other days, every day alike.

Also shown: each season, all 54 days, every forecast alike, days on either side of zero. Afterwards the same on the [corrected tables of #2272](https://github.com/DenisSergeevitch/whales2human/pull/2272), whose range fault touches these speeds. They are not merged, so the published tables decide.

## What could this detect?

[`--check`](check.txt) gives the published partial r again, then makes up the next movement 400 times for each row: the fit, a planted link, and the real leftovers with the sign of whole days drawn at random.

| Planted partial r | (1) beside own movement | (2) and the older course | Second score, (1) |
| ---: | ---: | ---: | ---: |
| 0 | 14 | 10 | 2 |
| 0.05 | 78 | 61 | 11 |
| 0.10 | 195 | 178 | 40 |
| 0.15 | 366 | 321 | 123 |
| 0.20 | 399 | 393 | 211 |

So for (1) a link of the published size will be seen. **For (2) the published +0.10 is seen in only 45%**, so a miss there will not count against it. The second score is weak and only shown.

**Dropped before any real score:** the first design fitted and scored with one vote a day on all 54 days. On made-up outcomes it found a planted 0.25 in 91 of 400, since days with one forecast ruled the fit. We compared seven scores on made-up outcomes and kept the one that saw most with false alarms near 10 of 400.

A link, if it holds, does not show that whales attend to each other. A course they share does the same, as T-1522 says.
