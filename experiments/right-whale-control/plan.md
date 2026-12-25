# Plan: did right whales get harder to harpoon too?

Written before any strike of a right whale was split by time, year or ground. Owner @NikitaZhidkov, work by Claude Code.

## Question

Whalers in small boats struck (harpooned) fewer of the sperm whales they saw once a ground had been hunted for a few years. [Whitehead, Smith and Rendell 2021](https://doi.org/10.1098/rsbl.2021.0030) read this as sperm whales learning from each other, one family from another. The same logbooks hold thousands of days with **right whales**, which do not live in lasting families. **Did whalers' success with right whales fall in the same way after a ground was opened?**

No sound was recorded. Nothing here can say anything about calls.

**Closest result.** [T-1834](../../theories/current/whalers.md) checked the sperm whale fall on the same workbook. It found the fall smaller (log ratio +0.57), resting on one opening (1822), and could not separate it from a change of the whole fleet over the years, because time since the opening and the calendar year went together (0.87). PR #2425 asks if ships nearby see fewer sperm whales after a strike. Neither looks at another species. The paper compared the first whalers with later ones in other oceans, but no other species.

**Shared data.** The workbook, voyages and logbooks of T-1834. The days with right whales were not scored there, only counted together (see "Already seen").

## Why right whales, and what each answer means

| Explanation of the sperm whale fall | Right whales |
| --- | --- |
| Something every newly opened ground shows: ships, crews, record keeping, crowding, fewer whales left, or each whale learning by itself | fall too |
| Something special to sperm whales, such as learning between families | no fall, or a clearly smaller one |

- **If they fell too,** a fall of this kind needs no families. The sperm whale fall would then not be evidence for learning between families. It would not show that sperm whales did not learn.
- **If they did not,** the general causes above lose ground, and the claim gets stronger. It would not prove it: right whales are slower, swim in smaller groups and were hunted twenty years later.

Right whales have what the sperm whales lack: grounds opened at different times. In 1844 to 1846 the west was new while the east was old. In 1848 and 1849 the Japan Sea was new. So calendar years can be held fixed. And 29 voyages hunted on new and on old grounds, so one crew can be compared with itself.

## Data

Workbook of [S1834W](../../SOURCES.md#s1834w-whaling-logbooks), sheet 1, CC BY 4.0, checksum in [inputs.sha256](inputs.sha256). Each row is a voyage, date, position, encounter, species, whales struck. `Lon` is positive **east** here: on 81,722 days it equals the longitude in the full logbook file of whalinghistory.org. T-1834 says west. That changes nothing there, since its distances and place terms are the same in the mirror. Here grounds are boxes on the map, so it matters.

1. Rows with the same `VIDYearSSeq` and `Jul` are one day. Position, date and activity come from its first row. It is a right whale day if any row has `Species` "Right". Whales struck are summed over those rows.
2. A day is dropped if `Activity` is not "Unspecified", or if it has one row and the same `VIDYearSSeq` has no row the day before or after (rules 1 and 2 of T-1834).
3. Only days north of 10° N.
4. **First sighting:** the earliest right whale day within 1,000 km, in any voyage. **Lag** is the time since then in years of 365.25 days.
5. Scored: 30° to 61° N. Further north many "right whales" were bowheads.
6. Left out: **silent voyages**, with at least 10 encounters of any species and no strike of any species. T-1834 showed that their strikes were not written down. They still date the first sighting.
7. **Early:** lag under 2.4 years. **Late:** 5 to under 26. The rest is not used in the test.
8. Grounds, by longitude east: Japan Sea (under 142.5° and south of 52° N), Okhotsk and Kurils (other places under 156°, from 44° N), Kamchatka (the rest under 180°), East (from 180°).

| Days / voyages | Early | 2.4 to 5 years | Late | 26 and more |
| --- | ---: | ---: | ---: | ---: |
| East | 148 / 14 | 684 / 30 | 1,557 / 52 | 25 / 2 |
| Kamchatka | 654 / 22 | 215 / 14 | 125 / 37 | 6 / 4 |
| Okhotsk and Kurils | 48 / 6 | 330 / 15 | 160 / 22 | 32 / 2 |
| Japan Sea | 315 / 12 | 91 / 13 | 254 / 12 | 56 / 3 |
| **All** | **1,165 / 44** | 1,320 / 54 | **2,096 / 80** | 119 / 9 |

3,261 scored days of 95 voyages. 29 voyages are in both arms, 19 of them with 5 days or more in each. 822 days of 27 silent voyages are left out. The correlation of lag and year is 0.56. The full list by year is in [counts.txt](counts.txt). For comparison, T-1834 had 178 early days of 14 voyages.

## Already seen

- T-1834's published table: right whale encounters with a strike, 1,162 of 4,338 and 259 of 936, all years together.
- For the made-up trials: 0.30 right whales struck a day over all lags together, a spread between voyages of about half the mean, and day-to-day scatter as in a Poisson draw. Not split by lag, year or ground.
- History books say right whales became scarce in the North Pacific within ten years, and some whalers called them shy later. So a fall would be no surprise.

## The test

Poisson regression with log link of whales struck a day on: early (1 or 0), ground (4), calendar years in five groups (to 1843, 1844-45, 1846-47, 1848-49, from 1850), sine and cosine of the season, and source (Maury or Census of Marine Life). The season angle is 2π·doy/365.25 with doy = (Month − 1)·30.4 + Day. **b** is the coefficient of early: the log of the early rate over the late one. The interval is the middle 95% of 20,000 draws of voyages with replacement (seed 20261224).

The published fall is b = 0.75, half of it 0.37 (both from the plan of T-1834).

| Verdict | Rule, first that fits |
| --- | --- |
| **Right whales fell too** | b at least 0.37, interval above 0, and b above 0 without each of the four grounds in turn |
| **No such fall** | upper end below 0.37 |
| **Not at the published size** | upper end below 0.75 and lower end at or below 0 |
| **Undecided** | all else |

## Planned checks, no part of the verdict

1. Calendar years not held fixed.
2. **One crew with itself:** only the 29 voyages in both arms, one level per voyage in place of the years.
3. Each ground alone, without year terms.
4. Days with at least one strike in place of whales struck.
5. Silent voyages kept.
6. "Whale" counted as right whale, north of 40° N, beside right whales alone there. The archive says "whale" means right whale in about a third of Maury's abstracts.
7. Grounds of 500 and 2,000 km. 10° to 50° N as in the paper.
8. Other splits of time against 5 to 26 years: under 1, and 2.4 to 5. **A false opening:** 5 to 7.4 years against 7.4 to 26. A fall as large there would be a slow trend, not something about a new ground. Raw rates by lag.
9. Sperm whales and right whales in one and the same model, that of T-1834, and the difference, with voyages drawn 5,000 times for each. Again with the calendar year (one straight line) added.

After the score a second program, written apart, will repeat the counts and b from the full logbook file of whalinghistory.org.

## Made-up trials

Real days, voyages, grounds and years. Strikes are drawn with mean 0.30 a day, a factor per voyage (gamma, SD 0.5) and one per ground and year (SD 0.2), shared by all ships there. 400 tables, 200 draws each, [all rows](controls.txt).

| World | Fell too | No such fall | Not at the published size | Undecided |
| --- | ---: | ---: | ---: | ---: |
| No change | **2.8%** | 49.2% | 44.5% | 3.5% |
| No change, nothing shared by ships | 1.8% | 47.0% | 48.5% | 2.8% |
| No change, ground-years differ twice as much (SD 0.4) | 4.5% | 42.2% | 47.5% | 5.8% |
| **Planted fake:** whole fleet loses 10% a year, no effect of a new ground | **0.5%** | 57.0% | 39.2% | 3.2% |
| The same fake, calendar years not held fixed | **46.5%** | 4.5% | 29.0% | 20.0% |
| Planted fake: 15% of the voyages with only late days lose all strikes, kept in | 5.0% | 34.0% | 54.2% | 6.8% |
| Published fall | **96.2%** | 0% | 1.2% | 2.5% |
| Published fall, but the east was opened long before our first logbook, so no fall there | 91.0% | 0% | 3.2% | 5.8% |
| Half the published fall | 44.2% | 3.5% | 39.2% | 13.0% |

The rule finds the published fall in 96% and gives a false one in at most 5%. The fake trend is why years are held fixed: without them it would pass for a fall in 46%. With no change at all the test says "no such fall" in about half of the tables and "not at the published size" in most others. Check 2 alone finds the published fall in 98% and a false one in at most 3.2%. In the planned model the intervals cover the truth in 89 to 96% of the tables, a little under 95% in some worlds. The scoring code was run once on made-up strikes (`dry`).

## What it cannot show

- **Fewer whales, or wiser ones.** Strikes are counted per day with whales in sight. As right whales were killed off, a day would hold fewer of them, and strikes a day would fall without any learning.
- It cannot tell a whale that learned by itself from one that learned from others.
- The first right whale day in these logbooks is not the first hunt. The east was opened in 1835, our first day there is in 1839.
- Right whales from an old ground may have come to a new one. They would not be new to whalers.
- There are only four grounds. Something that happened to one ground in its first years cannot be excluded.
