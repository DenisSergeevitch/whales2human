# T-3834 · Are they surely two whales? The rule of T-2097 was wrong. Depth stands, course is open, pace is not shown

T-3834 · owner @abarsegov, with a Claude Code agent ([#3834](https://github.com/DenisSergeevitch/whales2human/pull/3834)). 27 December 2026. [Plan in three steps](plan.md), each public before its score. **A second look at recordings used before, so exploratory.**

**Two different whales heard minutes apart hunt at a like depth. Whether they also swim a like course is open, a like click pace is not shown.** We had said so before for depth, course and click pace, with a rule that could take one whale for two. @weals-theater [showed that](https://github.com/DenisSergeevitch/whales2human/pull/3784).

- **By our new rule,** tested on single whales first and planned before its scores, all three likenesses stay, up to 25 minutes apart.
- **By a still harder one,** made afterwards, which a wrong distance cannot fool, only the depth is sure. Course and pace come out smaller and touch zero.
- **By their size,** which needs no distance at all, [depth and course pass a planned test and the pace does not](../two-sizes/README.md): +0.40 (0.28 to 0.51), +0.32 (0.20 to 0.45) and +0.09 (-0.04 to 0.20), 1 to 45 minutes apart. A [last check](../two-sizes/README.md#one-whale-swimming-on) and [errors in the loudest pairs](../two-sizes/README.md#errors-in-the-pairs-that-count-most) leave the depth above 0 and the course open.
- For longer waits hardly any pair is left, so there we cannot tell.

This is no sign that whales listen to each other. Food, water or company that all whales of a place share would do the same.

## What was wrong

T-2097 asks whether an earlier whale foretells how the next one hunts. If the "next" whale is the first one again, that is no news. So we kept only pairs too far apart for one whale to swim. But we measured the time from the last click of one track to the first of the other, and the places in the middle of each track. A whale also swims while it clicks.

- [`ends.py`](ends.py) puts each of the 4,399 published whales where it was at **the start and the end** of its track ([table](ends.csv.gz)). 518 of the 3,081 published pairs in the test seasons could have been one whale.
- That was not enough. [`one_whale.py`](one_whale.py) cuts a silence of 1 to 8 minutes out of single tracks and asks whether the two parts are one whale. In the test seasons the rule said "two" in up to **9.8%** of them ([output](one-whale.txt)). All these are more than 2 km away, where our distances jump.
- So the rule got more room with distance, 300 m near the recorder and up to 2 km at 4 km, until only 1% of single tracks were called two.

## What is left

Likeness is 0 for strangers and 1 for the same. The interval is 95%, days drawn anew.

| All seasons, surely two whales | Likeness | Later whales, days | Without 10 and 11 September 2018 |
| --- | ---: | ---: | ---: |
| **Course** | **+0.49** (0.39 to 0.59) | 616 on 46 | +0.51 (0.40 to 0.63) |
| **Depth** | **+0.32** (0.23 to 0.42) | 1,385 on 92 | [by season](sure.txt) |
| **Click pace** | **+0.21** (0.11 to 0.34) | 746 on 54 | +0.21 (0.11 to 0.37) |

Depth had its own planned vote on the test seasons alone, and it stands: +0.26 (0.17 to 0.46), without the two heavy days +0.33 (0.06 to 0.55), less the hour of the day and strangers at the same spot +0.26 (0.19 to 0.54). As a forecast it takes 9.2% (1.9 to 22.1) off the squared error on 380 later whales, and 13.3% (5.1 to 21.7) on the other two seasons ([output](sure.txt)). Pace and course were judged on all seasons together, because the test seasons alone have too few days ([output](more-score.txt)).

**By the wait** ([output](waits.txt), after the scores):

| Wait | Course | Depth | Click pace |
| --- | ---: | ---: | ---: |
| 1 to 5 minutes | +0.36 (0.09 to 0.50) | +0.39 (0.30 to 0.53) | +0.21 (0.06 to 0.38) |
| 5 to 12 | +0.43 (0.26 to 0.64) | +0.32 (0.22 to 0.47) | +0.14 (0.00 to 0.33) |
| 12 to 25 | +0.52 (0.32 to 0.69) | +0.25 (0.13 to 0.36) | +0.21 (0.10 to 0.37) |
| 25 to 90 | 27 pairs | 109 pairs | 55 pairs |

## Tried to break it

- **A rule that a wrong distance cannot fool** ([`broken.py`](broken.py), [output](broken.txt)). Our bearings are good even where distances jump. So we asked only for the way across the line of sight, with every distance taken 30% too long:

  | Surely two by the bearing | Likeness | Later whales, days | Days turned round at random as high |
  | --- | ---: | ---: | ---: |
  | **Depth** | **+0.41** (0.33 to 0.51) | 608 on 62 | none of 20,000 |
  | Course | +0.22 (0.00 to 0.34) | 218 on 31 | 5.1% |
  | Click pace | +0.14 (-0.01 to 0.28) | 270 on 32 | 4.1% |

  Nearly all these pairs are 12 minutes apart or less. Depth holds at 1 to 5 minutes (+0.41) and at 5 to 12 (+0.46, 0.25 to 0.54). **Why are course and pace smaller?** Compared at the same waits, distances and angles, pairs that only the first rule calls two are more alike in pace than those that both do, by 0.25 (0.08 to 0.52). For course it is 0.13 (-0.08 to 0.52), for depth -0.04 (-0.21 to 0.12) ([output](angles.txt)). So whales that came back may be part of the likeness in pace. We cannot exclude it for the course.
- **Tracks that broke.** In 373 places a track ends and another begins within a minute, at the same bearing. Mostly that is one whale. The rule calls 3% of them two, so 1% is too kind for such tracks.

- **Whales that come back and still pass.** If every pair that fails the rule were one whale, 1% of errors would let 283 of the 3,739 depth pairs pass wrongly, 125 of 1,624 for pace and 105 of 1,391 for course. 3% would let 866, 382 and 322 pass. Without that many pairs nearest to the limit all three stay above 0, with 3% at +0.32, +0.19 and +0.47. If instead they were exactly the pairs that speak loudest, 1% of errors would leave only the course, +0.18 (0.03 to 0.32), and 3% nothing of any of the three ([output](leak.txt)). That is a hard case and not a likely one. It is no lower bound either, another choice could do more.
- **Near whales only.** Closer than 2 km the rule never erred. There the depth gives +0.43 (0.26 to 0.65), 139 pairs on 21 days.
- **Single days.** Without any one day the depth stays between +0.23 and +0.35 in the test seasons. With whole runs of days turned round at random it comes as high in 1.1% there, and in none of 100,000 in the other two seasons ([a second program](recount.py) that shares no line with the first, [output](recount.txt)).

## What it takes back

- **The oldest forecast for far whales has no such protection.** T-2097 gave -11% for course, -9% for depth and -7% for pace with "only whales too far away to be the same one", 12 to 90 minutes later. It took the time between the starts of two recordings and no room for wrong distances. With both put right [8, 10 and 92 whales are left](hour-tables.txt), and nothing can be said.
- **By distance, "an hour" cannot be shown for surely different whales.** The arrays hear about 4 km. In 25 minutes a whale can cross most of that. By [size](../two-sizes/README.md) it can for the depth, to 1.5 hours.

## Limits

- The 1% was set on the same recordings, on tracks our program had followed without a break. For broken ones it is up to 3%.
- **Some tracks do not fit themselves.** @weals-theater [showed](https://github.com/DenisSergeevitch/whales2human/pull/3784) one whose two ends lie 3.7 km apart after two and a half minutes. We asked it of all 4,399 ([`own_ends.py`](own_ends.py), [output](own-ends.txt)): from 3 to 4 km away the ends of 33% of the tracks of the test seasons are farther apart than a whale can swim, by more than the spare way of the rule in 1.4%. Nearer than 2 km it is 2.2% and none. **Without all tracks whose ends are too far apart, by the rule with the spare way,** depth is +0.33 (0.24 to 0.61) and not +0.26, course +0.52 (0.47 to 0.65) and not +0.44, pace +0.20 (0.07 to 0.58) and not +0.19. Asked after all scores, no vote. It says nothing on whales that came back.
- The rule by the bearing was made after all scores had been seen. It has no vote, and we still let it weaken what we say.
- The test seasons are worth 3.2 equal days for depth, because two days hold most of the whales. The planned test could find a likeness of 0.62 in 32% of draws, one of 0.35 in 6%, and none where there is none ([output](sure-power.txt)).
- Nearly all of it is Blake Escarpment.

**Next:** the same rule and a [plan written blind](https://github.com/abarsegov/whales2human/blob/claude/pacific-boxes/experiments/pacific-boxes/plan.md) for four arrays off Canada that nobody here has listened to. [How many days it takes](needed.txt).

**What would refute it:** a new season at any array of this kind where whales that are surely two by this rule are no more alike than whales of other days.

[Commands](../README.md#are-they-surely-two-whales) · Source: [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences · Our page: [What hunting whales share](../../discoveries/shared-hour.md)
