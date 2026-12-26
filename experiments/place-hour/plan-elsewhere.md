# Do whales of other years go the same way at Cape Hatteras and three other places? Plan

Owner @abarsegov, with a Claude Code agent. Written on 26 December 2026, 07:07 UTC, after the [score at Blake Escarpment](score-years.txt) and before any drift of one year was set beside another year's at these places. Program: [elsewhere.py](elsewhere.py).

## Why

At Blake Escarpment whales of other years do not go the way of these whales ([page](../../discoveries/way-of-the-place.md)). Two questions are open further north and south.

- **A. A habit of the hour.** At 24 recorders [our first test](README.md) stayed undecided, and inside the Gulf of Maine a side result spoke for a habit.
- **B. A steady current at Cape Hatteras.** This is the second place where whales [shared a course](../../discoveries/shared-course-hatteras.md), and the Gulf Stream runs along its edge. That page says that a current is not ruled out. Whales carried by a steady current would go the same way in every year.

**Prediction: neither.** I am less sure of B.

## What was known before

- Two whales of one recording at the four places of our two earlier tests together: +0.25. Cape Hatteras +0.56 (0.22 to 0.88), Virginia unclear. @GusevV1987 finds Hatteras [less certain](https://github.com/DenisSergeevitch/whales2human/pull/3140).
- Strangers within one deployment there, 3 to 15 and 15 to 60 days apart, were looked at in the first test and are not clearly alike.
- Across years: not looked at. Without north it could not be.

## Test

- **Whales:** the published tables of [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986), another author's tracks. A bearing in four minutes or more, not on days of other animals, 70% or more of the clicks fit the array. Bearings only, no distances. 1,714 whales, 194 encounters: Cape Hatteras 484, Virginia Canyons 776, Jacksonville 231, Wilmington 223 ([output](count-elsewhere.txt)).
- **Compass:** `north` of [#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158), 13 deployments, errors of 0.4 to 3.0 degrees. Charleston Bump has too few whales, Savannah Deep a north in one year only.
- **Drift:** slope of the compass bearing in degrees a minute.
- **Score:** sum of cos(difference of bearings) x drift x drift, over the sum of the sizes. 1 is always the same way, 0 no relation. A recording with n whales counts each as the root of 1/n.
- **A:** whales of different deployments at one place, at least 30 days apart, within 1.0 hour of the same time of the clock (UTC). All four places together.
- **B:** the same at Cape Hatteras alone, at any hour.
- **Units:** whole encounters, runs of dates at most two apart. 4,000 draws, 95%, widened by the rule of #2716 and #2969.

| Verdict, for each of the two | Rule |
| --- | --- |
| **A USUAL WAY** | the widened interval is above 0 |
| **NOT THE MAIN CAUSE** | its upper end is below 0.125, half of what two whales of one recording scored, and below half of the control |
| **UNDECIDED** | all else |

The control is the same score for whales of one stay up to 1.6 hours apart. A current straight towards or away from the recorder makes no drift. Then the control is low too, and the test says "undecided".

## Tried on made whales first

60 worlds each, the real places, moments, bearings and errors ([output](worlds-elsewhere.txt)). For A half of the usual way is steady and half a daily round, for B it is steady.

| Share of a usual way in the common way | A: usual way / not the main cause / undecided | B |
| ---: | --- | --- |
| none | 0 / 87 / 13% | 0 / 95 / 5% |
| a quarter | 30 / 20 / 50% | 35 / 37 / 28% |
| a half | 78 / 2 / 20% | 55 / 17 / 28% |
| all | 100 / 0 / 0% | 87 / 0 / 13% |

**So B can miss a current that makes half of the common way in one of six cases.** One that makes all of it was never missed.

## Beside it, without a vote

Each place alone, any hour for all four, and whales of one stay from 0 to 72 hours apart.

**What it cannot say.** A current or habit of one season escapes. An eddy of the Gulf Stream that comes for days escapes as well. Whatever comes out is published.

## Added after the score, 26 December 2026

The text above is as it was before the score. Two things in it are wrong or were done otherwise.

- **The first score did not follow this plan.** It names "whales of different deployments", but the program told deployments apart by a year cut out of the name, so `JAX2018-494` and `JAX2018-511` counted as one. That left out 84 of 21,559 pairs of A. The [first output](score-elsewhere.txt) stays, the [corrected one](score-elsewhere-corrected.txt) has +0.052 in place of +0.051 and the same interval. B is unchanged. The [made-up whales](worlds-elsewhere.txt) were counted with the first set of pairs.
- **"Other years" is not exact.** Different deployments can lie in one calendar year: 995 pairs of A and 8,004 of 79,064 pairs of B. Without them A is +0.058 (-0.037 to 0.169) and B +0.010 (-0.060 to 0.135), both undecided, no vote ([output](after-check.txt)).
