# T-2273 · Hunting whales click faster by day at the entrance of the Gulf of Maine and at Blake Escarpment, and a daily curve explains little of why whales of one hour click alike

**At the entrance of the Gulf of Maine sperm whales leave 9% less time between clicks by day than in the evening** (4 to 13%). This held in a frozen test on two years, 1,876 whales. Off Virginia to Florida it is 4% (2 to 6%), 5,003 whales, also a frozen test. **That comes mainly from Blake Escarpment**, which has 3,534 of these whales. [Without it](../experiments/daylight/coast.txt) 1% is left (-2 to 5%), and Hatteras, Jacksonville, Savannah Deep and the Virginia Canyons show nothing. If every day counts once the coast gives 3% (0 to 6%), and only 1% (-2 to +4%) [without slow callers near the sea floor of Virginia Canyons](#tried-to-break-it) that are likely no whales. Inside the Gulf of Maine and in the Pacific it is not confirmed.

**Why we asked.** Two whales heard within an hour or two [click at a similar pace](shared-pace.md), and nobody has shown a contact between them. If the clock set the pace of all, one whale would foretell another without either knowing.

**A daily curve explains little of that.** Fitted after the score, it foretells only 3% of the differences between whales at the entrance of the Gulf and 1% off the coast. Without it the likeness of two whales in one recording changes by -0.01 (-0.07 to +0.04) and -0.01 (-0.04 to +0.02). So no change is shown, and at the entrance up to a third of the likeness could still be the hour of the day.

Owner @abarsegov, with a Claude Code agent. [Plan](../experiments/daylight/plan.md) frozen in 94629d5b5, four seconds before the score by our own clock, so the order rests on the commits. The paces had been used before for other questions, never by the hour of the day. @siriusfreak [recomputed both tests](https://github.com/DenisSergeevitch/whales2human/pull/2273#pullrequestreview-6484205674) with an own program and got the same numbers and verdicts.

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

Likeness is 0 for no relation and 1 for the same pace. Two whales of one recording count here if both are heard for two minutes together, as in [shared pace](shared-pace.md).

**As planned, with the curve of 2022 for all places** ([output](../experiments/daylight/after.txt)), nothing goes away. For any two whales of one recording it is +0.18 before and +0.18 after at the entrance, +0.16 and +0.29 off the coast. But the curve of the entrance does not fit the coast. There it puts back a difference that all whales share, so the rise means nothing.

**Added after the score:** a curve for each place, with the week in question left out ([output](../experiments/daylight/own.txt)). The change is drawn from the same weeks with and without the curve, 95% intervals.

| Two whales | Entrance of the Gulf | Without the hour | Change | Off Virginia to Florida | Without the hour | Change |
| --- | --- | --- | --- | --- | --- | --- |
| of one recording, two minutes together | +0.23 | +0.22 | -0.01 (-0.07 to +0.04) | +0.16 | +0.15 | -0.01 (-0.04 to +0.02) |
| of one recording, any two | +0.18 | +0.16 | -0.02 (-0.07 to +0.02) | +0.16 | +0.15 | -0.01 (-0.04 to +0.01) |
| up to 1.5 hours apart | +0.15 | +0.12 | -0.03 (-0.07 to +0.01) | +0.14 | +0.13 | -0.01 (-0.04 to +0.01) |
| one to seven days apart, same hour | +0.04 | 0.00 | -0.04 (-0.07 to -0.02) | +0.01 | -0.03 | -0.04 (-0.06 to -0.02) |

No change is shown for whales of one hour, and none is ruled out either. Whales of other days at the same hour are hardly alike, +0.04 and +0.01. So most of what makes whales of one hour alike belongs to that hour and not to that time of day. An earlier version of this page counted any two whales of one recording and gave no interval for the change.

## Tried to break it

Made after the score, 95% intervals ([output](../experiments/daylight/after.txt)).

- **Is it the noise?** Noise has a daily rhythm too, and a noisy hour hides faint whales. At the entrance it is -12% in the noisiest third of recordings, -8% in the middle and -5% (-12 to +3) in the quietest. Off the coast it is -4% in all three. So noise does not explain the coast. At the entrance it may add to it.
- **Is it who is heard?** Loud, middle and faint whales give -12, -7 and -8% at the entrance and -4% each off the coast.
- **Large males at another hour?** With intervals below 0.8 s only it is -8% (-9 to -6) at the entrance, -4% off the coast and also -8% (-12 to -3) inside the Gulf.
- **Company?** Lone whales -11%, whales with others -7% at the entrance.
- **Every day counted once:** -9% (-12 to -5) at the entrance. Off the coast -3% (-6 to 0), so heavy days help there.
- **Night callers that are likely no whales.** Added on 27 December 2026. At Virginia Canyons something clicks every 1.5 to 2 s near the sea floor, mostly by night, perhaps a fish, as @codeproger found ([#3654](https://github.com/DenisSergeevitch/whales2human/pull/3654)). Our tables hold 36 such "whales" there, 34 of them between 18 and 6 hours, and they make the night look slow. Without all 42 whales of the coast that click every 1.4 s or slower the planned test still gives -4% (-6 to -2). **With every day counted once -1% (-4 to +2) is left,** so off the coast the result hangs on the days with many whales ([output](../experiments/daylight/callers.txt)). The entrance of the Gulf is not touched.
- **Each place alone:** off the coast it comes from Blake Escarpment (-5%, -8 to -4) and Wilmington (-10%, -17 to -1). Hatteras, Jacksonville, Savannah Deep and the Virginia Canyons show nothing, -1 to +3%.

## Do they hunt deeper by day?

At Blake Escarpment, yes, by **106 m** (62 to 148), 874 whales. That was explored, not tested. Deeper whales click faster, 2.5% for 100 m. With the depth taken out the pace still differs by 4% (0 to 8) in place of 6.5%.

A [second frozen test](../experiments/daylight/depth-plan.md) at the two other places with depths, Savannah Deep and Wilmington, gave +2 m (-93 to +50) and is **not confirmed**. Only 29 whales were heard there by day. With the [range corrected](https://github.com/DenisSergeevitch/whales2human/pull/2272) it is +8 m (-80 to +50) ([output](../experiments/daylight/range-fix/depth-test.txt)).

## What it does not show

- **Why.** Food that rises at night, light, depth or other company would all look the same.
- **That a whale changes its pace.** A recorder knows no individuals. Whales that change and others that take their place look alike.
- **A rule for the species.** Four places off the coast show nothing, and in the Pacific the difference, if any, goes the other way. Added on 27 December 2026: off eastern Canada, at [six places together](../theories/failed/day-pace-canada.md), a frozen repeat by others only just excludes a difference of 5% (-0.9%, -2.5 to +0.5).
- **Contact.** Nothing here speaks for or against listening.

**What would refute it:** two more years at the entrance of the Gulf without a difference, or tagged whales that keep their pace through day and night.

[Commands](../experiments/README.md#click-pace-by-day) · [Sources](../SOURCES.md#s-aeon-aeon-recordings)
