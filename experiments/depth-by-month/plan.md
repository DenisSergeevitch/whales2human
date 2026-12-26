# Plan: do hunting whales share a depth mainly from September to December?

Owner @cheack, with Claude Code. Parents: [Shared depth](../../discoveries/shared-depth.md) (T-1257) by @abarsegov and [#2713](https://github.com/DenisSergeevitch/whales2human/pull/2713). Exploratory: every depth here was scored before. It can pass no check of the progress bar.

## Question

With every day alike, two whales of one minute hunt at similar depths beyond range in 2017-2018 (+0.43) and 2018-2019 (+0.44), but not in 2019-2020 (-0.06), the one season with a planned test. The two older seasons together are higher by 0.49 (0.14 to 0.83). Why?

- **Time of year.** 27 of the 61 station-days of the older seasons fall in September to December, and 1 of 26 in 2019-2020. If the likeness belongs to those months, for example through the food of autumn, the seasons do not disagree.
- **The season itself** was different, or the older results were lucky.
- **Worse measurement in 2019-2020** is unlikely: by the [echo check of #2272](https://github.com/DenisSergeevitch/whales2human/pull/2272) 31% of tracks do not fit at the main recorder of 2017-2018, and 12 to 15% at the three others of that site.

**Seen before this plan:** the values by season above, the values of some single days (the heaviest days of each season, the six lowest of 2019-2020), and that 10 September 2018 is a heavy day with a high likeness. **Not seen:** any value by month. We looked for month, season and time of year on the pages and pull requests about shared depth and found no such split. All encounters are those of the parents.

## Score

[`month.py`](month.py) uses [`depth.py`](depth.py), the program of #2713 without a change. A day's value is the mean, over its pair-minutes, of the product of the two standardised depths less that of whales from other days within 10% of the ranges. [Every rule](https://github.com/DenisSergeevitch/whales2human/pull/2713) is in the plan of that pull request and at the head of the program. Each station-day has one vote. The month is that of the station-day. **Late** is September to December, **early** January to August. The cut was set by where 2019-2020 has days, before any value by month.

1. Older seasons, late less early.
2. Early months only, older seasons less 2019-2020.

95% intervals draw station-days again 10,000 times, each group by itself.

| 1. above 0 | 2. above 0 | Reading |
| --- | --- | --- |
| yes | no | **The time of year can explain the weak season** |
| no | yes | **It does not. The season differs in the same months** |
| yes | yes | Both play a part |
| no | no | **Undecided** |

Beside it, without a verdict: each older season alone, and the same split for the neighbours' slope in the forecast of the next two minutes ([#2714](https://github.com/DenisSergeevitch/whales2human/pull/2714)).

## What could this detect?

[`--check`](check.txt), 200 made-up seasons in each row. Every whale gets the depths of a whale of another day at its range, and a share of the variance is made common to the recording.

| Common share late, early, early in 2019-2020 | 1. above 0 | 2. above 0 |
| --- | ---: | ---: |
| 0.30, 0.30, 0.30 | 7 | 5 |
| 0.45, 0.45, 0 (the season differs) | 6 | 101 |
| 0.45, 0, 0 (only the time of year) | 145 | 3 |
| 0.45, 0.20, 0.20 | 64 | 10 |
| 0.60, 0.20, 0.20 | 118 | 2 |

So a likeness of autumn alone is found in 73%, a true difference of the season in 51%. "Undecided" is a likely outcome and says little.
