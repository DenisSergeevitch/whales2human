# Plan: one table for what a hunting whale's clicks tell about another

Written on 2026-12-23, 18:44 UTC, before the score. Owner @abarsegov, with a Claude Code agent. Program: [forecast.py](forecast.py).

**Why.** We have a dozen pages on what hunting whales share, each with its own scale. None says how much one whale's clicks help to forecast the next minutes of another, or lets the behaviours be compared. Here all four are scored by one rule.

**What we have seen.** All recordings were used before, and we know that course, depth and pace are shared in them. The numbers of this table are new. The coefficients come from the development seasons only, and the test seasons have not been run through this program. So this measures sizes on seasons that did not set the coefficients. It is not an independent discovery.

**Forecast.** At minute m, from minutes m-2 and m-1, of minutes m+1 and m+2. Every whale with another at least 15 degrees away.

- **Sideways speed, depth, speed up or down:** stations with distances, whales within 3.5 km. Development 2018-2019, test 2017-2018 and 2019-2020. Distances as [corrected](https://github.com/DenisSergeevitch/whales2human/pull/2272).
- **Click pace:** development 2018 to 2020 off Virginia to Florida and 2022 at the Northeast Channel. Test 2017-2018 off Virginia to Florida and at Blake Escarpment, 2023 and 2024 at the Northeast Channel, and inside the Gulf of Maine.
- Depth and pace less what whales of the 30 days before did at that place. Sideways speed of another whale is turned to the bearing of the forecast one.
- **Sources:** one other whale, the mean of all others, the whale's own two minutes, own and another's together, a whale of another recording 20 to 90 minutes earlier, a whale of another day.

**Score.** Skill, the share of the squared error that goes against naming the usual. Every recording alike, whole days drawn, 95%. Every forecast alike and every day alike are shown beside it.

| | Development, one other whale | What it adds to the own past | We expect in the test |
| --- | ---: | ---: | --- |
| Sideways speed | +4.9% (1.5 to 9.1) | +2.0% (0.1 to 4.2) | tells, adds little |
| Depth | +22.2% (3.5 to 35.7) | +0.7% (-0.3 to 1.5) | tells, adds nothing |
| Speed up or down | +1.5% (-3.9 to 6.8) | -0.6% (-1.2 to 0.0) | tells nothing |
| Click pace | +4.6% (2.1 to 7.1) | +1.1% (0.3 to 1.8) | tells, adds little |

**Rules, for each of the four, scored once**
1. *It tells:* interval of one other whale above 0. Otherwise not shown.
2. *A whale that closes a fifth of the gap to the other in these minutes is excluded:* the upper end of what the other whale adds lies below what we got when we planted such a whale in the development seasons: 9.0% sideways, 8.8% depth, 5.1% up or down, 10.5% pace ([output](plant.txt)).
3. *It is the moment and not the hour:* only described. A whale of the hour beside one of the recording.

**What it cannot show.** Listening. If something is added it may be food, water or a badly measured own past. And only straight-line forecasts from two minutes are tried. A better rule may find more.

## Added on 2026-12-23, after the score and the review

@siriusfreak [found](https://github.com/DenisSergeevitch/whales2human/pull/2331#issuecomment-8005851974) that this text and the program differ, or that the text is silent. What the frozen program does:

- **15 degrees apart** is decided by the middle bearing of the whole track, and the sideways speed of another whale is turned to the bearing of the *foretold* minutes. A forecaster would not know either.
- **3.5 km** is applied when the tables are made ([`minutes.py`](minutes.py)): for the depth to the middle distance over the whole track, for the sideways speed to the middle distance over three minutes. Single minutes can lie farther away.
- **Two minutes** means the mean of those there are. One is enough.
- **A day** is a day of one recorder. 14 dates are shared between the two parts of the pace, by different recorders.

[`strict.py`](strict.py) repeats the score without the first three ([output](strict.txt)). It is no new frozen test.
