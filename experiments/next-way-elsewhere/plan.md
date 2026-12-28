# Plan: do the whales around it foretell where a hunting whale goes next, away from Blake Escarpment?

26 December 2026 · @codeproger with Claude Code (Claude Opus 5.6) · stage `LISTENER` (does a whale respond to what others do?) · tests [T-1522](../../discoveries/group-keeps-course.md) at other places ·
written before any forecast away from Blake Escarpment was compared with what came after it

## The question

[T-1522](../../discoveries/group-keeps-course.md) by @abarsegov found that the way of its neighbours helps to foretell where a hunting whale goes in the next two minutes, beside the whale's own movement.
All but 30 of its 1,297 forecasts and all but 4 of its 54 station-days come from one place, Blake Escarpment. The page names this limit itself.
**Does the forecast work at other places, when the program that follows the whales cannot look ahead?**

This is a check of a known finding, not a new one. The gain is small: at Blake Escarpment, on the data used to choose the rules, neighbours save 1.6% of the squared error (0.4 to 2.8). A yes would say that this is no peculiarity of Blake.
**It would not say that a whale listens.** The cue is where the clicks of others come from, not a sound with a meaning. We do not know which whales these are, nor whether one heard another. Whales that swim one way for hours, for any reason, give the same.

## Closest results

| Result | What it leaves open for us |
| --- | --- |
| [T-3245](../../theories/current/opposite-drift.md), same click tables: does the drift of a whale across the recorder, 135° away or more, foretell the side to which another one moves? Inconclusive, 32 of 53 blocks where 33 were needed. Its other neighbours did not help the own drift either: loss 0.2281 with them, 0.2274 without | Fixed small votes for a side, not a slope. Tracks made with the whole recording in view. 326 of its 345 ADEON rows from Blake |
| [T-1522](../../discoveries/group-keeps-course.md), and [T-1254](../../discoveries/shared-course.md) before it | Nearly all Blake. A neighbour counted as apart from the whale by the whole track, the later part included |
| [T-3175](../../discoveries/newcomer-course.md): a whale first heard later moves the way of those before, +0.33 (0.12 to 0.53) at Virginia Canyons, Hatteras, Jacksonville, Charleston Bump and three places in the Gulf of Maine | One drift for a whole track, own movement no rival. A recorder that turns a little is not ruled out |
| A shared way at the same moment: held off [Hatteras](../../discoveries/shared-course-hatteras.md) (T-1976) and in the first test in the [Gulf of Maine](../../discoveries/gulf-course.md) (T-2233), not in [T-1782](../../theories/failed/shared-course-elsewhere.md). The second test of T-2233 gave no verdict, and [three more recorders](../../discoveries/gulf-second-look.md) (T-2388) did not confirm it. [#3591](https://github.com/DenisSergeevitch/whales2human/pull/3591), open: control failed, nothing claimed | Not ahead in time |
| [T-2311](../../discoveries/own-course.md): courses an hour apart. [T-3166](../../theories/current/whole-velocity.md): speed towards or away from the recorder, not shown | Another time scale, another movement |
| [#3419](https://github.com/DenisSergeevitch/whales2human/pull/3419), open: click pace on top of a drift forecast, 304 forecasts, none at Blake. Neighbours beside the own drift gave nothing: loss 0.2333 with them, 0.2329 without | Neighbours 15° away with a fixed weight, the side 90 to 150 s later, tracks made with the whole recording in view. No slope, and a turning recorder is not a term |
| [#3450](https://github.com/DenisSergeevitch/whales2human/pull/3450), open: windows known too late for a forecast | It asks for tracks made of past clicks only, which we make |

**Shared encounters.** Every test recorder was used before, by T-1782, T-1976, T-2613, T-3175, T-3245, #3419 or T-3112, partly on the same days and so on the same whales. **This is exploratory reuse under a rule fixed beforehand, not a test on unseen whales.**
We know the numbers in the table above, and those that the pages of T-3245 and #3419 print by place. **These two speak against a large gain.** New are three things together: two minutes ahead, any neighbour 12° away or more at places other than Blake, a program that cannot look ahead.

## What would tell the explanations apart

- **The recorder turns, or all bearings jitter together.** Then all whales drift the same way round. Whales that share a way drift the same way round on one side of the recorder and the opposite way round on the other. The score has both as separate terms.
- **Water carries all of them.** From one recorder this looks like a shared way, and **we cannot exclude it at any place.** At Northeast Channel the tide is strong, so it is counted apart and cannot carry the claim. At Hatteras it is the [strongest rival](../../discoveries/way-of-the-place.md), so the score is also given without Hatteras.
- **The recorder tilts.** This moves the bearings of high whales much like a shared way does. At 1° a minute it does little to the score, at 3° a minute it passes for a shared way (made-up clicks, below). We know of no lander here that tilts for hours: the known changes of lean are [single steps](../whale-minutes/moved.csv).
- **The whale's own movement already tells it.** It is in every score, over the last two minutes and the last four.
- **A way kept for hours.** Then whales of earlier recordings tell as much. Reported, no vote.

## Recordings

Click tables of [T-2986](../../tools/whale-minutes.md) by @lemonleks, made from the sound of [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) (University of New Hampshire and JASCO, kept by NOAA):
32 recorders on the sea floor, SHA-256 in [`inputs.csv`](inputs.csv). We use time, direction, height and loudness of every click. Not the whale numbers and not the echo marks: both were given with the whole recording in view. No sound is read.

- **Development:** the four recorders at Blake Escarpment. **Test:** the 28 others.
- **Used:** recordings with `fit` of 70 or more (the share of loud clicks, in %, whose delays fit the array) on days that [`days.csv`](../whale-minutes/days.csv) does not mark `other` (other animals). Both are judged from the whole recording or day. Only the following of whales and the forecast know nothing of what comes later.
- **Left out because others keep them closed:** the files marked `held` in [T-1545](../adeon-coupling-files.csv), and at Northeast Channel the 545 dates marked `held` in [#1863](https://github.com/DenisSergeevitch/whales2human/pull/1863) ([list](closed-days.csv)), both by @yesetsissenov. A file is matched by the number of its recorder and its start time.
  Also the 71 recordings with coda-like runs [left out by T-3112](../silent-neighbour/left-out.csv).
- **Left out because T-1254 or T-1522 made forecasts there:** Savannah Deep 30 November 2018, 24 April 2019, 1 August 2019, 12 April and 17 August 2020, Wilmington 11 May 2020, Charleston Bump 8 August 2020.
- If two recorders of one place have recordings on one UTC date, in the tables of T-2986, only the one whose first recording is earlier counts on that date.
- **Known faults** ([list](../../tools/known-faults.csv)): the directions come from the corrected tables, for the upside-down and the leaning recorders too. Unusable stretches fall to `fit`. HAT2018-381 leans by some 15° and the tables have it upright, and at HAT2019-378 two hydrophones are probably swapped: the score is also given without these two.

Forecasts by place ([output](results/counts.txt)). A forecast without an outcome is not scored, so the result is about whales that are still followed two minutes later.

| | Forecasts | With an outcome | Weeks | Equal weeks, by number of forecasts |
| --- | ---: | ---: | ---: | ---: |
| Blake Escarpment, development | 4,578 | 4,032 | 61 | 12.4 |
| Virginia Canyons | 1,119 | 748 | 40 | 16.6 |
| Cape Hatteras | 279 | 191 | 28 | 5.7 |
| Savannah Deep | 163 | 138 | 19 | 6.3 |
| Wilmington | 160 | 124 | 25 | 12.9 |
| Jacksonville | 134 | 107 | 13 | 5.1 |
| Gulf of Maine, second site | 50 | 32 | 8 | 3.8 |
| Charleston Bump | 4 | 4 | 2 | 1.6 |
| **Seven other places** | **1,909** | **1,344** | **135** | |
| Northeast Channel, apart | 2,234 | 1,156 | 59 | 25.5 |

56% of the test is Virginia Canyons, so a yes speaks mainly for that place unless the others agree.

## Rules

**Limits.** Bearings are rounded to 0.1°, as in the tables, and run from −180° to 180°. A distance that lies on a limit in degrees counts as inside (5°, 2.5°, 4° and 8°) or as far enough (12°), with a tolerance of 0.000001°.

**Directions.** Time is cut into half minutes from the start of the recording to the last full one before its length in the tables (`seconds`). Clicks higher than 60° are dropped. In each half minute we slide a window 5° wide over the bearings, starting at each click in order of bearing, and take the first of those with the most clicks, 10 at least.
Its middle is the median of its clicks. The direction is the median of all free clicks within 2.5° of that middle, again 10 at least. Then all clicks within 5° of the direction are taken away and the search goes on. It ends at the first window or direction with fewer than 10 clicks.

**Tracks.** For every half minute, all pairs of a track and a direction are put in order of distance from the last bearing of the track. Of equal distances the older track comes first, then the direction found first. A pair is joined if neither is taken yet and the distance is at most 4°, or 8° after one empty half minute. A track with two empty half minutes ends. A direction without a track starts one. The clicks of a track are those behind its directions. The program never goes back.

**A moment** is every second minute, 2, 4, 6 ... minutes after the start, up to two minutes before the last full half minute ends. Only clicks before it are used.

**A whale** at a moment is a track with directions in three or more of the last eight half minutes, one of them in the last two, whose clicks in these four minutes are like those of a hunting whale. Clicks are taken from the loudest to the quietest, of equally loud ones the earlier first, and one that lies less than 0.3 s from a click already kept is dropped.
Of the intervals between the kept clicks those under 3 s count, 15 at least. Their median is 0.35 to 2 s. Of the pairs of consecutive intervals both under 3 s, 10 at least, half or more differ by less than a fifth of the earlier one.

**Drift** is the slope of a straight line through the bearings of the half minutes, three at least, in degrees a minute, all alike, cut at ±4. `last`: the last four half minutes. `long`: the last eight, which at the first moment are the same four. `next`: the four after the moment, the outcome.

**A forecast** is made for a whale with a direction in the last half minute and three in the last four, if it has a neighbour.

**A neighbour** is another whale at that moment. In the half minutes that both have among the last eight, two at least, they are always 12° or more apart. And it is no echo: of the clicks of the track with fewer of them in the four minutes, less than a quarter have a click of the other at one fixed delay (any stretch of 10 ms between 1 s before and 1 s after).

**The way of the neighbours.** A way (u, v), along two level axes of the recorder, moves a whale at bearing *x* by −u sin *x* + v cos *x*, as if all were equally far. We take the (u, v) with the least sum of squares over the `long` drifts of the neighbours, each at its last bearing, plus u² + v². The last term pulls to zero. `way` is what this (u, v) does to a whale at the last bearing of the forecast whale.

**A turn.** `spin` is the sum of the neighbours' `long` drifts over their number plus one. This is what a turning recorder does to every whale.

## The score

**The slope of `next` on `way` in a least-squares fit of `next` on `way`, `last`, `long` and `spin`,** no constant, every forecast alike.

**The interval** leaves out one unit at a time. A unit is an ISO week of one place, by the UTC date at which the recording starts. With G units and slopes b₁ ... b_G the error is √((G − 1)/G · Σ(b_g − mean)²). The degrees of freedom come from the weight of the units, not from their number. The units are *worth* (Σw)²/Σw², where w is the sum in a unit of the squares of what is left of `way` after a fit on the other three. The 95% interval is the slope ± Student's t for worth − 1 degrees of freedom, 1 at least, times the error.

**The claim rests on the seven other places together.** We take the first row that applies.

| The interval | Reading |
| --- | --- |
| all above 0 | **The neighbours, or water that carries them all, foretell it. A turning recorder does not explain it** |
| all below +0.19, half of the slope at Blake (+0.380) | Less than half of the slope at Blake. A noisier recorder can do this too |
| anything else | Too uncertain to tell |

**Northeast Channel** is read by the same table, but it changes nothing in the claim, because of the tide. If its reading differs we say so.

**Reported, no vote:** the slope of `spin`. `way` without `spin`. `way` beside the same made from whales of earlier recordings (begun at most 1.5 hours and ended at least 4 minutes before the moment, one drift for each hunting track with four directions or more) and beside one way fitted to these and the neighbours together.
Squared error against the whale's own drift, with the numbers fitted at Blake (alone 0.113 `last` + 0.269 `long`, together 0.111 `last` + 0.240 `long` + 0.380 `way` − 0.162 `spin`), 95% from 2,000 draws of weeks. Only forecasts whose neighbours are all more than 90° away, without `spin`: this speaks against a steady turn only, for jitter alone makes it positive.
Runs of dates with at most two empty days between them as units. Without the week with the most weight w. Every week alike (each forecast weighs one over the number in its week).
Without Virginia Canyons, without Hatteras, without its two doubtful recorders, each place alone, all if 8 weeks or more are left. **Neighbours of another recording:** every recording gets another one of the same recorder, 3 to 30 days away (999 draws) or of the same day (99 draws), and each of its whales the neighbours of a random forecast of that one, less those closer than 12° to it.
Forecasts left without any are not counted. If the slope stays, it does not come from the whales heard at that time. We expect about 0 for other days.

## What could this study detect?

**The smallest slope worth finding is half of that at Blake, +0.19. This study would probably miss it.** [`live.py gate`](live.py) takes the whale's own drift, `way` and `spin` out of the true outcomes and prints nothing of them, lets a coin decide for every week whether what is left changes its sign, plants a slope and reads it by the table above.
Whole weeks stay together. Seed 7, 400 tries each, none failed ([output](results/gate.txt)):

| Planted slope | 0 | 0.10 | 0.19 | 0.25 | 0.38, as at Blake |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Seven other places: yes** | 2% | 13% | 39% | 60% | **92%** |
| less than half of Blake | 36% | 12% | 1% | 1% | 0% |
| too uncertain | 63% | 75% | 60% | 39% | 8% |
| yes without the heaviest week | 2% | 11% | 34% | 54% | 86% |
| yes without Virginia Canyons | 4% | 8% | 16% | 23% | 57% |
| yes at Northeast Channel | 3% | 13% | 38% | 64% | 98% |

The interval holds the planted slope in 94 to 97%. **We go on, with a narrow claim:** a slope as at Blake would be found. If the reading is "too uncertain", a slope half as large stays possible, and we say so and do not call it absent.

**The whole path on made-up clicks** ([`live.py sim`](live.py), [output](results/made-up.txt)). Three to five whales with a way of their own and wandering, 640 recordings each, tuned so that their own drift tells about as little as at Blake:

| Made-up sea | The score | `way` without `spin` |
| --- | ---: | ---: |
| ways of their own only | +0.01 (−0.10 to +0.12) | −0.02 (−0.08 to +0.04) |
| a shared way of 0.33 m/s | **+0.26 (+0.16 to +0.36)** | +0.27 (+0.22 to +0.32) |
| a recorder that turns, 0.4° a minute | +0.00 (−0.10 to +0.11) | **+0.27 (+0.22 to +0.33)** |
| bearings that jitter together, 1° | +0.05 (−0.07 to +0.16) | −0.33 (−0.40 to −0.26) |
| a recorder that tilts, 1° a minute | +0.03 (−0.08 to +0.13) | +0.04 (−0.02 to +0.10) |
| a recorder that tilts, 3° a minute | **+0.17 (+0.07 to +0.27)** | +0.24 (+0.18 to +0.29) |
| a shared way and jitter | +0.26 (+0.13 to +0.39) | −0.16 (−0.23 to −0.10) |

The numbers in the first column are standard deviations: each recording draws its own way, turn or tilt around zero. So without `spin` a turning recorder passes for a shared way, and jitter hides one. With `spin` neither does. This is why the score has it.

**Nothing looks ahead.** Up to 40 recordings of each recorder, 648 in all, were cut off at the moment of a forecast and random clicks put in place of the rest. All 648 forecasts stayed the same ([output](results/build.txt)).

## What we saw before writing this

**At Blake Escarpment,** true outcomes ([output of the last version](results/development.txt)). In this order, `way` beside the own drift only:

| Version | Slope |
| --- | ---: |
| drifts cut at ±8 | +0.33. Cut again before the fit at 4, 3 or 2: +0.33 to +0.29. With weights that make weeks more alike: +0.38 and +0.46 |
| drifts cut at ±4 in the program | +0.35 |
| without the echo marks of T-2986, which look ahead | +0.30 |
| without the closed files of T-1545, whose list we had not known: **all versions before had read their tables, at Blake** | +0.26 |
| bearings rounded and limits as above, after the second program had shown that they matter | +0.28 |

`spin` was reported from the start. After a review we made the slope beside `spin` the score because of the made-up clicks: +0.37 (+0.23 to +0.50) then, **+0.38 (+0.24 to +0.52) in the frozen version**. The limits alone moved it between +0.37 and +0.40.
There the neighbours add little to one pooled way, +0.10 (−0.05 to +0.24), as in T-1522. The rule for hunting clicks was chosen by how well it finds the whales of T-2986, not by a slope.

**At the test places:** the numbers of forecasts, and the spread of `way` and of the outcome. An earlier version of the gate had left the true relation in what it mirrored. Its output could hint at the size of the relation, not at its sign. We saw that output for all test places and changed no rule because of it. Northeast Channel then still held the closed dates of #1863.

## Replay

Python 3.11 or newer, numpy, scipy, pyarrow. From the root of the repository, with two folders of your own outside it:

```sh
python3 experiments/next-way-elsewhere/live.py fetch CLICKS      # 0.8 GB
python3 experiments/next-way-elsewhere/live.py build CLICKS OUT  # results/build.txt, half a minute
python3 experiments/next-way-elsewhere/live.py count OUT         # results/counts.txt
python3 experiments/next-way-elsewhere/live.py dev OUT           # results/development.txt
python3 experiments/next-way-elsewhere/live.py sim               # results/made-up.txt
python3 experiments/next-way-elsewhere/live.py gate OUT          # results/gate.txt
python3 experiments/next-way-elsewhere/live.py score OUT         # not before this plan is public
python3 experiments/next-way-elsewhere/second.py CLICKS NAME ... # NAME: recorders, as in recorders.csv
```

[`second.py`](second.py) was written from the text of this plan by another agent that had not seen `live.py`. At Blake it gives the same slope and interval to three decimals ([output](results/second-development.txt)), and at all places the same numbers of forecasts ([output](results/second-counts.txt)).
Only the limit +0.19 was changed in it afterwards. If the two differ in the score by more than 0.005 or in the reading, nothing is claimed until the cause is found.
