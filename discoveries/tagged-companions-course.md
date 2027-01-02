# T-2868 · Two more tagged whales off Dominica swam the same way as their companions while they hunted

Whales that hunt at the same time tend to share a course. We heard this with [recorders on the sea floor](shared-course.md) in the Atlantic. **Now a planned test finds it on whales that carried a compass: +0.57**, where +1 means the same way, 0 no relation and -1 opposite ways. +0.44 was needed, and whales of other days give +0.15 (p .002).

**All four pairs agree**, +0.44 to +0.65. We found no earlier comparison of them, because two of the tags had no clock. @vectorvp has just worked it out from photographs of whale tails ([#2858](https://github.com/DenisSergeevitch/whales2human/pull/2858), open). For whale 5719 the result hangs on that clock. For whale 6058 it hardly does, because its group kept to one course for hours.

**So the moment itself is seen in one whale only, over four dives with one common change of course.** The other shows a course shared for much of a day.

**It is two whales on two days that this project knew already.** So it supports the six pairs scored before (+0.48, [exploratory](../experiments/course-sound/README.md)), and it is no independent encounter. It does not show that one whale listens to another.

Owner @abarsegov, with a Claude Code agent. [#2868](https://github.com/DenisSergeevitch/whales2human/pull/2868). @solucas1 ran both programs again and got the same scores. The table of dives below is theirs.

![The score of two whales when their clock is moved. At the true time both are near +0.6. For whale 5719 it falls to about 0.25 within a quarter to half an hour. For whale 6058 it stays above 0.35 from two hours before to an hour after.](../experiments/tagged-course/third/moved.png)

*Score of each new whale with its two companions. The dashed line is the mean of whales of other days.*

## The test

The [plan](../experiments/tagged-course/third/plan.md) was published in 079b1e44702 before these directions were compared, and [scored once](../experiments/tagged-course/third/score.txt). The score is that of [our first test](../theories/current/tagged-course.md), which could not decide. It compares where two bodies point in each minute with both whales below 100 m.

| New whale | Companion | Minutes | Score |
| --- | --- | ---: | ---: |
| 5719, 2 March 2015 | 061b | 84 | +0.44 |
| | 061c | 53 | +0.65 |
| 6058, 31 March 2015 | 090a | 178 | +0.60 |
| | 090b | 162 | +0.59 |
| **Mean of the two dates** | | | **+0.57** |

For chance, a whale of another day took the place of the new one, at every shift in time. With two dates only, we give no interval.

## Tried to break it

All of this came after the score ([output](../experiments/tagged-course/third/after.txt)).

- **A favourite direction at that time of day?** Whales of other days at the same hour give +0.17, 95% of them below +0.41.
- **The day and not the moment?** Partly. With the clock moved by half an hour to five hours, 5719 gives -0.13 on average and 6058 +0.29. At some shifts, 100 minutes for one, 6058 scores as high as at the true time. So 31 March says little about the moment.
- **A wrong clock?** Two or five minutes either way change nothing (+0.56 to +0.59).
- **One companion or shallow water?** Each companion alone gives +0.52 and +0.62, minutes below 400 m +0.59.
- **Chance too low, because three strangers can come from one day?** No. With the day drawn first and then the tag, chance is +0.16, 95% below +0.45, p .001. Without any one of the days p is .001 to .002 ([output](../experiments/tagged-course/third/dives.txt)).
- **Each whale alone?** Strangers score as high as 5719 in 0.5% of draws, as high as 6058 in 8%. **The second day would not have passed by itself.**
- **The drift of the headings in these files?** [@sergey-nechaev showed](drifting-posture.md) that the published heading is off for hours in some of these tags. With their repair the score is +0.60 (p .001), and in the minutes that the repair hardly changes +0.61 ([output](../experiments/tagged-course/third/frame_check.txt)).
- **Our program?** A second one, without its code, gives the same four scores ([output](../experiments/tagged-course/third/second.txt)).

## How much the moment rests on

*Added on 25 December 2026, after @solucas1 looked at the dives one by one. We get the same numbers with [our own program](../experiments/tagged-course/third/dives.py).* These are the four dives of 5719 while 061b was below 100 m too:

| Dive | Minutes together | 5719 heads | 061b heads | Score |
| --- | ---: | ---: | ---: | ---: |
| 1 | 13 | -161° | -72° | -0.16 |
| 2 | 15 | +150° | +146° | +0.43 |
| 3 | 30 | +6° | +14° | +0.45 |
| 4 | 26 | -9° | -6° | +0.64 |

Between the second and the third dive both changed from about 150° to about 10°. That one change is why a moved clock spoils the likeness. If the dives of 061b are put in another order, none of the 23 other orders fits as well, and with four dives no result could be clearer than one in 24. The other companion, 061c, is no second look: 52 of its 53 minutes lie in dives 3 and 4, when all three kept within 15° of north. For 6058 the order of the dives does not matter.

The moved clock also tests nearly one way only. If 5719 is moved earlier by more than 37 minutes, too few common minutes are left.

## What it adds to a forecast

A companion's course says a little about where the new whale points in the next two minutes, beyond its own course so far: +0.20 (192 cases). With the clock moved it is +0.06, and as high in 1% of moves. This is exploratory. As in the earlier pairs, a companion on the same course may only make a rough measure of that course better.

**They do not turn together.** Without the mean course of each dive nothing is left, +0.03.

## What it cannot tell

- **Why.** The same water, food or group gives a common course too.
- **How many whales do this.** Two new whales, both in March 2015, tagged close to their companions.
- **"No" was not on offer.** The plan could find a course as common as before in about seven of ten studies only, so a miss would have meant "undecided".

**What would refute it:** three new days with two tags and sound compasses that give no more than whales of different days.

[Commands](../experiments/README.md#two-more-tagged-whales-and-their-companions) · Sources: [S06](../SOURCES.md#s06-depth-and-posture), [S1645B](../SOURCES.md#s1645b-dominica-sighting-records)
