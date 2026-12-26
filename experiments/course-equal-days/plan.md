# Plan: does the shared course of 2017-2018 rest on its heavy days?

Owner @cheack, with Claude Code. Parents: [Shared course](../../discoveries/shared-course.md) (T-1254) and [T-1522](../../discoveries/group-keeps-course.md) by @abarsegov, and the [day-weight audit](../../discoveries/shared-course-leverage.md) (T-1731) by @SeiOkami. Exploratory, on tables already used. It can pass no check of the progress bar.

## Question

T-1731 gave each day of 2019-2020 one vote. The common velocity fell from +0.173 to +0.064 (-0.108 to +0.222), so that season leaned on few days. The same audit was never run on 2017-2018, where the pooled value is far larger. Either the whales of a usual day share a course there, or two days in September make the result.

**Seen before this plan**, from the page of T-1522: pooled +0.42 (0.35 to 0.52) on 26 station-days, +0.43 (0.25 to 0.59) without the two heaviest days, 20 of 26 days above 0, opposite sides -0.59 (-0.95 to -0.43) on six days. So a positive value is likely. **Not seen:** any value with every day alike, and the same-side product. We looked for "equal day" in all spellings we could think of on the pages of both seasons and in pull requests.

**Closest result and shared encounters:** T-1731, other recordings, same site. The recordings here are those of T-1522 and [#2710](https://github.com/DenisSergeevitch/whales2human/pull/2710).

## Score

[`days.py`](days.py) loads the program of T-1731 and changes nothing but the tables. The tables are scored as published and with the [range fault](https://github.com/DenisSergeevitch/whales2human/pull/2272) repaired.

- **Primary: the common velocity with every day alike, all 26 days, range repaired.** A usual day has a shared course if the 95% interval lies above 0. If it includes 0, this season leans on few days too.
- **Second: the gate of T-1731.** Same side above 0 and opposite sides below 0, pooled and with every day alike, with and without the two heaviest days. All eight intervals have to be on the right side.
- Also shown: both seasons together with every day alike, and all days on the wrong side.

## What could this detect?

`--check` ([output](check.txt)) replays T-1731 exactly and tries 200 made-up seasons for each size, at the real bearings, errors and pairs. Course of the day and own movement are random.

| Shared velocity planted | Own movement, m/s each way | Primary above 0 | Gate passed |
| ---: | ---: | ---: | ---: |
| 0 | 0.6 | 12 | 0 |
| 0.09 | 0.6 | 36 | 2 |
| 0.18 | 0.6 | 79 | 7 |
| 0.36 | 0.6 | 150 | 24 |
| 0.36 | 0.9 | 89 | 8 |

- **The gate can hardly be passed.** A real shared course as large as the published one passes it in 4 to 12% of seasons. So a gate not passed, here or in T-1731, is no evidence against a shared course.
- The primary measure finds a course of that size in 45 to 75%. A miss will not show that usual days have none.
- False alarms are 12 of 200, where 5 are expected. A lower end just above 0 is weak.

## Notes after the score

- The gate's low power "in T-1731" was claimed above from the places of 2017-2018 only. Tried afterwards at the places of 2019-2020 ([output](older.txt)): a shared velocity of 0.18 passes in 15 of 200 seasons, 0.36 in 48. The claim stands.
