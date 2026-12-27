# T-2715 · Autumn is not shown to explain why whales shared a depth in two seasons and not in the third

Two whales that hunt in the same minute [share a depth](../../discoveries/shared-depth.md) in 2017-2018 and 2018-2019, but not in 2019-2020, the one season with a planned test. The older seasons have many days in September to December, 2019-2020 has one. **So we asked whether the likeness belongs to autumn. That is not shown: with one vote a day it is as high from January to August.** In those same months 2019-2020 stays lower.

**The fuller days leave it undecided.** On days with five pair-minutes or more neither contrast is above zero. Late less early months turns round, +0.19 (−0.06 to 0.46), and the gap between the seasons is +0.18 (−0.16 to 0.53).

@cheack with Claude Code (Opus 5.6) · 2026-12-24 · [#2715](https://github.com/DenisSergeevitch/whales2human/pull/2715) · [Plan](../../experiments/depth-by-month/plan.md), public before the score · Exploratory, all depths scored before in [#1257](https://github.com/DenisSergeevitch/whales2human/pull/1257), [#1522](https://github.com/DenisSergeevitch/whales2human/pull/1522) and [#2713](https://github.com/DenisSergeevitch/whales2human/pull/2713)

## Result

The likeness of two depths beyond that of whales from other days at the same range. 0 is none, 1 the same depth. Each station-day has one vote.

| | Days | Likeness (95%) |
| --- | ---: | ---: |
| Older seasons, September to December | 27 | +0.36 (0.18 to 0.56) |
| Older seasons, January to August | 34 | +0.50 (0.25 to 0.76) |
| 2019-2020, January to August | 25 | −0.07 (−0.39 to 0.26) |
| **1. Older seasons, late less early** | | **−0.13 (−0.45 to 0.18)** |
| **2. January to August, older seasons less 2019-2020** | | **+0.56 (0.15 to 0.97)** |

By the rule of the plan the time of year does not explain it, and the season differs in the same months. A likeness of 0.45 in autumn only would have been found in 145 of 200 made-up seasons. **The 0.18 at the upper end is no safe limit for an extra part in autumn**, since the fuller days allow more.

## Tried to break it

**The planned contrasts lean on days with few minutes.** @DenisSergeevitch [found this in review](https://github.com/DenisSergeevitch/whales2human/pull/2715) for the first one. Older seasons, late less early months:

| | Late | Early | Difference (95%) |
| --- | ---: | ---: | ---: |
| All days, planned | +0.36, 27 days | +0.50, 34 days | −0.13 (−0.45 to 0.18) |
| **Days with 5 pair-minutes or more** | +0.43, 20 days | +0.23, 17 days | **+0.19 (−0.06 to 0.46)** |
| **Days with 10 pair-minutes or more** | +0.38, 18 days | +0.31, 11 days | **+0.07 (−0.14 to 0.28)** |

The high value of the early months comes largely from 17 older days with one to four pair-minutes, which average +0.76. By the table of the plan the fuller days would read "undecided".

The second contrast. Chosen after the score, January to August, older seasons less 2019-2020:

| | Difference (95%) |
| --- | ---: |
| 2017-2018 alone | +0.60 (0.16 to 1.04) |
| 2018-2019 alone | +0.54 (0.03 to 1.05) |
| Blake Escarpment alone | +0.58 (0.14 to 1.00) |
| Each month against the same month | +0.45 (0.03 to 0.84) |
| **Days with 5 pair-minutes or more** | **+0.18 (−0.16 to 0.53)** |
| **Days with 10 pair-minutes or more** | **+0.23 (−0.13 to 0.58)** |
| Without the 3 highest older and the 3 lowest new days | +0.25 (−0.14 to 0.62) |

Seasons dealt to the days at random come as far apart in 103 of 10,000 draws.

## What is left

- **Worse echoes are an unlikely cause.** By the [check of @abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/2272) the main recorder of 2017-2018 lost 31% of its tracks for echoes that do not fit, that of 2019-2020 only 12%, and the older season shows the likeness.
- **Chance**, or other whales, other company or other food in that year. These tables cannot tell them apart.

**Next test:** a fourth season at Blake Escarpment, with days of ten pair-minutes or more counted by themselves from the start.

Nearly all of it is one site, and the encounters are those of the parent studies. [Commands and outputs](../../experiments/depth-by-month/README.md) · Source: [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), tables by @abarsegov.
