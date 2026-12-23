# NEW · Hunting whales click faster by day in two regions, and that is not why whales of one hour click alike

**At the entrance of the Gulf of Maine sperm whales leave 9% less time between clicks by day than in the evening** (4 to 13%). This held in a frozen test on two years, 1,876 whales. Off Virginia to Florida it is 4% (2 to 6%), 5,003 whales, also a frozen test. Inside the Gulf of Maine and in the Pacific it is not confirmed.

**Why we asked.** Two whales heard within an hour or two [click at a similar pace](shared-pace.md), and nobody has shown a contact between them. If the clock set the pace of all, one whale would foretell another without either knowing.

**It does not explain them.** The hour of the day foretells only 3% of the differences between whales at the entrance of the Gulf and 1% off the coast. Take it out, and two whales of one recording are nearly as alike as before.

Owner @abarsegov, with a Claude Code agent. [Plan](../experiments/daylight/plan.md) frozen in 94629d5b5, four seconds before the score by our own clock, so the order rests on the commits. The paces had been used before for other questions, never by the hour of the day. No second person has checked it.

![Interval between clicks by solar time, against the usual at the recorder. At the entrance of the Gulf of Maine it is 5% longer around midnight and 8% shorter before noon. Off Virginia to Florida it goes the same way, 2 to 3% each side.](../experiments/daylight/daylight.png)

*Each point is the mean of three hours, with its 95% interval over weeks. Whales are compared with others at the same recorder within 7.5 days.*

## The planned tests

By day is 6 to 15 hours mean solar time, evening 18 to 24 hours. Whole weeks were drawn for the intervals.

| | Interval by day against evening | Whales by day, evening | Weeks | We expected | |
| --- | --- | --- | ---: | --- | --- |
| Entrance of the Gulf of Maine, 2022, where we found it | -17% (-20 to -14) | 372, 853 | 35 | | |
| **The same place, 2023 to 2025, main test** | **-9% (-13 to -4)** | 703, 1,173 | 59 | held | **held** |
| Inside the Gulf of Maine, nine recorders | -4% (-12 to +5) | 539, 584 | 77 | held | not confirmed |
| Off Virginia to Florida, seven places | **-4% (-6 to -2)** | 2,632, 2,371 | 237 | not held | **held** |
| Pacific, off California and Mexico | +14% (-5 to +33) | 208, 263 | 22 | do not know | not confirmed |

The last three have 98.33% intervals, as planned. [Output](../experiments/daylight/test.txt). The main test needed both years below 0: 2023 gives -10% (-15 to -6), 2024 to 2025 -8% (-14 to 0).

The effect is half as large as in the year in which we found it. That is common for a pattern picked because it was large.

## How much of the common pace is the clock?

We fitted a daily curve for each place, with the week in question left out, and took it from every whale ([output](../experiments/daylight/own.txt)). Likeness is 0 for no relation and 1 for the same pace.

| Two whales | Entrance of the Gulf | Without the hour of the day | Off Virginia to Florida | Without the hour of the day |
| --- | --- | --- | --- | --- |
| of one recording | +0.18 | +0.16 | +0.16 | +0.15 |
| up to 1.5 hours apart | +0.15 | +0.12 | +0.14 | +0.13 |
| one to seven days apart, same hour | +0.04 | 0.00 | +0.01 | -0.03 |

So whales of other days at the same hour are hardly alike. Whatever makes whales of one hour alike belongs to that hour, not to that time of day.

## Tried to break it

Made after the score, 95% intervals ([output](../experiments/daylight/after.txt)).

- **Is it the noise?** Noise has a daily rhythm too, and a noisy hour hides faint whales. At the entrance it is -12% in the noisiest third of recordings, -8% in the middle and -5% (-12 to +3) in the quietest. Off the coast it is -4% in all three. So noise does not explain the coast. At the entrance it may add to it.
- **Is it who is heard?** Loud, middle and faint whales give -12, -7 and -8% at the entrance and -4% each off the coast.
- **Large males at another hour?** With intervals below 0.8 s only it is -8% (-9 to -6) at the entrance, -4% off the coast and also -8% (-12 to -3) inside the Gulf.
- **Company?** Lone whales -11%, whales with others -7% at the entrance.
- **Every day counted once:** -9% (-12 to -5) at the entrance. Off the coast -3% (-6 to 0), so heavy days help there.
- **Each place alone:** off the coast it comes from Blake Escarpment (-5%, -8 to -4) and Wilmington (-10%, -17 to -1). Hatteras, Jacksonville, Savannah Deep and the Virginia Canyons show nothing, -1 to +3%.

## Do they hunt deeper by day?

At Blake Escarpment, yes, by **106 m** (62 to 148), 874 whales. That was explored, not tested. Deeper whales click faster, 2.5% for 100 m. With the depth taken out the pace still differs by 4% (0 to 8) in place of 6.5%.

A [second frozen test](../experiments/daylight/depth-plan.md) at the two other places with depths, Savannah Deep and Wilmington, gave +2 m (-93 to +50) and is **not confirmed**. Only 29 whales were heard there by day. With the [range corrected](https://github.com/abarsegov/whales2human/tree/claude/range-fix) it is +8 m (-80 to +50) ([output](../experiments/daylight/range-fix/depth-test.txt)).

## What it does not show

- **Why.** Food that rises at night, light, depth or other company would all look the same.
- **That a whale changes its pace.** A recorder knows no individuals. Whales that change and others that take their place look alike.
- **A rule for the species.** Four places off the coast show nothing, and in the Pacific the difference, if any, goes the other way.
- **Contact.** Nothing here speaks for or against listening.

**What would refute it:** two more years at the entrance of the Gulf without a difference, or tagged whales that keep their pace through day and night.

[Commands](../experiments/README.md#click-pace-by-day) · [Sources](../SOURCES.md#s-aeonp-aeon-pairs-of-whales)
