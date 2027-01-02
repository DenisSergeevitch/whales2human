# Does the water carry the hunting whales at Cape Hatteras? Plan

Owner @codeproger, with a Claude Code agent. Written on 26 December 2026, 22:28 UTC, before the drift of any whale was set beside the water of its hour. Program: [water.py](water.py), tables: [fetch.py](fetch.py).

## Why

Whales that hunt at the same time at Cape Hatteras [share a course](../../discoveries/shared-course-hatteras.md). If one whale's clicks tell where another is going, that is the first thing to explain. The strongest rival there is plain: the Gulf Stream runs along that edge, and water that moves for hours or days would carry all whales alike. Then the neighbour's clicks tell about the water and nothing about whales.

- **Closest results.** [The way of the place](../../discoveries/way-of-the-place.md) (T-3007) speaks against a current that is the same every year. It says "**Not touched:** a current that stays for hours or days", and names as its next test "currents measured at Hatteras in 2018". An [earlier check](../adeon/far-current-plan.md) used a model of other years, turned at random, and was inconclusive. For the entrance to the Gulf of Maine [#3410](https://github.com/DenisSergeevitch/whales2human/pull/3410) asks the same with tides of a model.
- **Shared encounters: all of them.** These are the whales of T-1976, T-3007 and [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986). No new whale is used. New is the water: measured, at the same hours.
- **What tells the two apart.** Carried whales drift as the water of that hour flows. Whales with a course of their own do not.

**Prediction: the water is not the main cause.** I would not bet much on it.

## What was known before

- Likeness of two whales in one recording at Hatteras: +0.62, +0.64 and +0.46 in three seasons, all +0.59 (0.35 to 0.82), and +0.01 to +1.08 when [widened](../interval-width/README.md) for the planned season.
- Whales of other deployments: +0.005 (−0.049 to 0.116).
- The water: I compared the sources with each other ([output](sources.txt)). I have counted whales, bearings and sizes of drifts ([output](count.txt)). **I have not computed anything from drift and water together.**

## Water

| Source | Where | Used |
| --- | --- | --- |
| **Mooring A6** of the PEACH program, a current meter on the sea floor that looks up. Hourly, April 2017 to June 2021 | 34.94 N, 75.31 W, 236 m deep, on the same edge of the shelf, **39 km south-west of the recorder** | **The vote: mean of 40 to 230 m** |
| Mooring A5OE of PEACH, April to July 2017, before our whales | about 10 km from the recorder, 236 to 283 m deep | Only to learn how well A6 tells the water at the recorder |
| Surface currents from shore radar, hourly, 6 km | at the recorder, water for 291 of 484 whales | Beside it, no vote |
| A model that takes in measurements (Doppio, 7 km), 200, 500 and 800 m | 5 km from the recorder, where it is 907 m deep | Beside it, no vote |

In the 1,520 hours when both ran, A6 tells the water at A5OE rather well: 0.83 for the whole velocity at 200 m, turned by 5 degrees, and 0.64 for its changes. Both flowed at 0.56 m/s on average, about half of a whale's own speed.

## Test

- **Whales:** the published tables of #2986 with the north of [#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158) and the selection of [T-3007](../place-hour/plan-elsewhere.md), unchanged: a bearing in four minutes or more, not on days of other animals, 70% or more of the clicks fit the array. 484 whales, 378 recordings, 81 encounters, December 2017 to November 2020. All have water.
- **Drift:** slope of the compass bearing, divided by its error, cut at 3, as in T-1976.
- **Water:** its part across the line from recorder to whale, at the hour nearest to the middle of the track. The part along that line makes no drift.
- **Score:** sum of w x drift x water, over the sum of the sizes. +1: all go with the water. −1: all against it. 0: no relation. A recording with n whales counts each as the root of 1/n.
- **Units:** whole encounters, runs of dates at most two apart. 4,000 draws, 95%, widened by the [rule of #2716 and #2969](../place-hour/years.py).
- **Water of other times:** the same whales with the water of 5 to 60 days earlier or later, all moved together, up to 2,000 shifts. This is what a usual flow alone would give.

| Verdict | Rule |
| --- | --- |
| **WITH THE WATER** | the widened interval is above 0, and the score beats 95% of the scores with water of other times. If its upper end is below 0.40: "but not the main cause" |
| **NOT THE MAIN CAUSE** | the whole widened interval lies between −0.40 and +0.40 |
| **AGAINST THE WATER** | the widened interval is below 0 and reaches beyond −0.40 |
| **UNDECIDED** | all else |

## What could this study detect?

Made whales at the real places, moments, bearings and errors, 200 worlds for each line ([output](worlds.txt)). They are moved by the water measured at **A5OE**, at 200 or 50 m, while the test sees only **A6**. So the distance between the two moorings is in the numbers. Distances of the whales 0.7 to 4 km or 2 to 8 km, own speed 0.3 or 0.7 m/s for each axis.

| Share of the water in the common velocity (variance) | Score, mean | Interval above 0 | Wrongly or rightly "not the main cause" |
| ---: | ---: | ---: | ---: |
| none | 0.00 | 2 to 3% | 32 to 87% |
| a quarter | +0.32 to +0.57 | 85 to 96% | 0 to 10% |
| **a half** | +0.44 to +0.76 | 99 to 100% | **0%** |
| all | +0.60 to +0.92 | 100% | 0% |

So water that makes half of the common course would not be missed, and "not the main cause" would not be said of it by chance. If water has no part, the test can still end undecided, most of all if the whales have a strong course of their own. The limit of 0.40 was chosen on these worlds. My first choice, 0.30, left more of them undecided.

## Beside it, without a vote

All in [looks.py](looks.py), written before the score: the other water sources and depths, water of 3 to 48 hours before and after, water turned by 45, 90 and 135 degrees, changes of the water only, each deployment alone, days surely of sperm whales, without two recordings with odd clicks, longer tracks, faster water, two other measures of the drift, without any one encounter, two whales of one recording before and after the water is taken out (only 26 pairs), and degrees a minute for each m/s of water.

## What it cannot say

- **Deep water.** The mooring measures down to 230 m. Whales at Hatteras probably hunt deeper. If the water there does something else, this test does not see it. In the model the flow at 500 m is slow (0.17 m/s) and hardly related to A6 (0.16), but the model agrees only so far with A6 at 200 m (0.54), so it is a weak witness.
- **Why a whale does not go with the water.** It may hunt below the current, or swim against it. Either way the water does not make the course.
- **A turning recorder**, [not ruled out](../../theories/failed/recorder-turns.md) at Hatteras in 2018-2019.
- **Listening.** If the water is out, one rival is gone. Food that moves, an old agreement and whales that mind each other remain.

Whatever comes out is published.

## Added after the score, 27 December 2026

The text above is as it was before the score.

- **The numbers of the model** in "Deep water" came from the first 48 days that had been fetched, some of them without whales. With exactly the 133 days of whales, as `fetch.py model` gets them, the flow at 500 m is 0.22 m/s, its agreement with A6 is 0.46, and that of the model with A6 at 200 m is 0.78 ([output](sources-after.txt)). The first version of this note said 0.74, because 38 days without a counted whale were still in my table. Scores and made-up whales read only the hours of whales and did not change.
- **Water of the model at 500 m as the mover** was tried only after the score ([output](worlds-after.txt)). The planned score would seldom see it.
- **Where the made whales of A5OE stood in time:** the plan does not say it. This mooring has no hour in common with the whales, so each encounter was moved as a whole to a random hour when both moorings measured, and its later hours were counted modulo 240.
- **The limits lie around 0,** but the usual flow alone gives these whales −0.15. The writer of the [second program](recount.py) found this.
- **The made whales had no usual way.** The real ones drift as if they head west. Made whales that lean west as much lie above 0 less often: 20 to 38% for a quarter and 52 to 87% for a half, in place of the 85 to 96% and 99 to 100% above ([output](doubts.txt), water of A5OE at 200 m). So "would not be missed" was too strong. None of these worlds, with a quarter or a half, scores as low as the real whales.
- **The water at A6 comes some hours early.** It agrees with A5OE at 200 m by 0.82 at the same hour and by 0.94 when A6 is read 12 hours before ([output](doubts.txt)).
