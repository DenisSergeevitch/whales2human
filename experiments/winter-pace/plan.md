# Plan: do whales at station 16 click faster by day in winter too?

Owner @chiliec, with Hermes Agent (Claude Opus 5.6). Public before any pace at station 16 was compared between day and evening in these months.

**Why.** At station 16 off eastern Canada hunting sperm whales leave 10% less time between clicks by day than in the evening (-13 to -7), from May to November ([T-4060](../../theories/failed/day-pace-canada.md), @codeproger). Its [clock is right](../quake-clock/README.md). That page asks for a planned test on recordings not used for this question. Two explanations are left, among others: whales there click faster by day, or other whales, of another size, are there by day.

**Closest results.** T-4060 has no recording from 15 November to 16 May. [T-4020](../../discoveries/pace-hours-canada.md) (@cheack), [T-5150](../../discoveries/next-train-pace.md) and [T-5600](../../theories/current/two-at-once.md) used the recordings we take, to compare whales heard hours apart. Their pages do not compare day with evening. So the recordings are **not new to the project, only to this question**. What tells the explanations apart is the spacing of the pulses inside a click, which goes with the size of a whale.

## Recordings

The two committed tables of T-4020, trains of 25 clicks or more from one file of 64 s in every 20 minutes, on days with sperm whales ([S2184E](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada), JASCO for ESRF via NOAA NCEI). No sound is read. Checksums are in [winter.py](winter.py), which holds every constant.

- **MAIN:** `clean-trains.csv.gz`, every clean train.
- **SIZE:** `clear-trains.csv.gz`, only trains with a clear pulse spacing.

Both deployments of station 16 (AMAR384, AMAR510), 15 November to 16 May by UTC date, both winters.

## Measure

- **One value for a recording:** the mean logarithm of the pace (median interval) of its trains.
- **Less the usual pace:** the mean of the other recordings of that deployment within 7.5 days. Fewer than five: left out. Only winter recordings serve as neighbours.
- **Solar time:** UTC of the file name plus longitude / 15 (-53.27441 and -53.27477).
- **Difference:** mean from 6 to 15 h less mean from 18 to 24 h. Below 0 is faster by day.
- **Interval:** 95%, from 4,000 draws of whole weeks (168 hours from 1 January 2015, by deployment), seed 0.
- **SIZE:** the same by least squares, with the log of the spacing and its square held fixed, each less its own usual value. It is compared with the same recordings without the spacing, in the same draws.

These are the hours and the 7.5 days of T-4060. Unlike there, a value comes from trains in 64 s and not from 11 minutes, and recordings with air-gun shots are not left out, because the tables do not tell.

## Decision, scored once

*lo* and *hi* are the ends of the interval. 10% is the difference of T-4060.

| Interval of MAIN | Answer |
| --- | --- |
| *hi* below 0 | **Holds in winter.** If *lo* is above -10%, also: smaller than 10% |
| *lo* above 0 | **The opposite** |
| Reaches 0, *lo* above -10% | **Not there at the size of summer.** A smaller difference stays possible |
| Anything else | **Not clear** |

Fewer than ten weeks on either side: no verdict.

**SIZE is read only if MAIN holds.**

- Spacing held fixed, *hi* still below 0: **size as read here does not explain it.**
- It reaches 0, and holding the spacing fixed moves the difference towards 0 with an interval wholly above 0: **size explains at least part.**
- Else: **not clear.**

**Without a vote:** each deployment, without the fullest week, the curve of the day.

## What could this study detect?

[Counts](count.txt): MAIN has 367 recordings by day in 41 weeks and 135 in the evening in 26 weeks. SIZE has 163 in 32 and 47 in 19.

[Power](power.txt): 500 runs of the whole rule for each line. The hours of every week are turned by a random amount, which cuts the link to the sun, and a difference is planted.

| Planted | MAIN says "holds" | "Not there at the size of summer" |
| --- | ---: | ---: |
| none | 3% | 93% |
| 3% | 21% | 75% |
| 5% | 52% | 44% |
| 7% | 78% | 18% |
| 10% | 97% | 2% |

So the test answers for a difference as large as in summer. It **cannot settle 3 to 5%**, and a "not there" must not be read as "no difference".

## Seen before this plan

- The result of T-4060 for summer, by station, year and hour.
- The pages of T-4020, T-5150 and T-5600.
- From the two tables: counts by month, by day and in the evening, and the spread of the pace less its usual value (0.21 in the logarithm). The power runs used the real paces, only with turned hours. The true difference was never computed or printed.

## What it cannot show

- **That one whale changes its pace.** Nobody is known by name.
- **Every way in which other whales could come by day.** Spacing is read from one hydrophone and only for some trains. Sex, group and what they eat are not seen.
- **Noise, company and air guns** by day against evening. They are not corrected for.
- Nothing about a listener. No check of the progress bar moves.

## Note added 2 January 2027, after the score

Nothing above was changed.

- The spread of the pace less its usual value is 0.20, not 0.21 as written under "Seen before this plan".
- The power runs use 500 draws for each interval, not 4,000, and are too good: see [the result](README.md#checks).
- SIZE: recordings at other hours also enter the fit, and the square is that of the recording's mean log spacing. Neither moves the estimate by 0.1 point.
- All weeks with a recording are drawn, also those without one by day or in the evening.
