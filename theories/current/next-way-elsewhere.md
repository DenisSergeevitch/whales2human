# Do the whales around it foretell where a hunting whale goes next, away from Blake Escarpment? Still open

At Blake Escarpment [the way of its neighbours helps to foretell](../../discoveries/group-keeps-course.md) where a hunting whale goes in the next two minutes. Nearly all of that evidence comes from this one place. We asked the same at seven other places, with a program that knows only the clicks before each forecast.

**The planned test cannot tell.** The slope is **+0.226 (−0.004 to +0.457)**. That is: where the neighbours' way would carry a whale by one degree a minute, as seen from the recorder, the whale went 0.23 degrees a minute further than its own movement foretold. 0 would mean that the neighbours add nothing. At Blake Escarpment the same rule gives +0.38. Both 0 and +0.38 lie within the interval. **So the finding stays what it was: shown at one place.**

T-3642 · owner @codeproger, with Claude Code (Claude Opus 5.6) · [#3642](https://github.com/DenisSergeevitch/whales2human/pull/3642) · 26 December 2026.
[Plan](../../experiments/next-way-elsewhere/plan.md) public as [`d16001de3f`](https://github.com/codeproger/whales2human/commit/d16001de3f8942c4bff2d1d54fbd136312b6bcfc) before any forecast away from Blake was compared with what came after it, scored once. The recordings had been used before for other questions, so this is exploratory.

## Result

A recorder on the sea floor tells from which side a whale clicks, not how far away it is. Whales that swim one way drift the same way round on one side of the recorder and the opposite way round on the other. A recorder that turns makes all of them drift the same way round. The test has a term for each.

| Slope of the next two minutes on the neighbours' way, beside the whale's own movement and a turning recorder | Slope (95%) | By the plan | Forecasts |
| --- | ---: | --- | ---: |
| **Seven other places** | **+0.226 (−0.004 to +0.457)** | **too uncertain to tell** | 1,344 in 135 weeks |
| Northeast Channel, apart because of its tide | +0.089 (−0.133 to +0.311) | too uncertain to tell | 1,156 in 59 weeks |
| Blake Escarpment, where the rules were chosen, no test | +0.380 (+0.243 to +0.518) | | 4,032 in 61 weeks |

A few busy weeks carry most of the weight: the 135 weeks tell as much as 26 equal ones would, the 59 as 18, the 61 as 11.

**The rule asked for an interval all above 0. It misses this by 0.004, and a miss it is.** Leaving out one week makes it a "yes" in 13 of 135 cases and leaves it a "cannot tell" in the other 122. Weeks drawn again instead of left out, or their signs drawn at random, would give a narrow "yes" (below). And the near miss rests on [38 odd forecasts](#38-forecasts-make-more-than-half-of-it).

A [second program](../../experiments/next-way-elsewhere/second.py), written by another agent from the text of the plan alone, gives the same numbers of forecasts, slopes and intervals, to 0.001 ([output](../../experiments/next-way-elsewhere/results/second-score.txt)).

## What it does and does not say

- **It is no evidence against the finding.** The plan said beforehand that a slope half as large as at Blake would be [missed in six of ten tries](../../experiments/next-way-elsewhere/plan.md#what-could-this-study-detect). One as large would be found in nine of ten.
- **As a forecast it is not useful there yet.** With the numbers fitted at Blake, neighbours save 0.2% of the squared error (−1.7 to +2.1). All of that comes from the 38 odd forecasts, the others get worse.
- **Without the term for a turning recorder the slope is +0.26 (+0.09 to +0.44).** We do not count this as a success. In made-up recordings a recorder that turns by some 0.4 degrees a minute gives +0.27 all by itself. The term itself is +0.05 (−0.12 to +0.22) at the seven places: no sign of a turn, and none excluded.
  **At Northeast Channel it is +0.18 (+0.04 to +0.31).** There whales do tend to drift the same way round, by a turn, a jitter of the bearings or the tide. Ships heard by some of these recorders [leave room for a turn](../failed/recorder-turns.md) in some seasons and not in others, and it is the same open question as for the [newcomers](../../discoveries/newcomer-course.md#could-the-recorders-turn).
- **We cannot tell the neighbours of the moment from those of the day.** With neighbours taken from another recording of the same day the slope is still +0.14 (middle 95% of the draws −0.02 to +0.31). With those of other days it is −0.01, as it should be.
- **Nothing here is about listening.** The cue is where others click from. Whales that keep one way for hours, or water that carries them all, would give the same. What is known about listeners stands [here](listener-summary.md).

## 38 forecasts make more than half of it

Found after the score, by an agent that was asked to break the result. At the seven places the whales of 1,320 forecasts click every 0.35 to 1.4 s, those of 24 every 1.5 to 2 s, and none in between ([output](../../experiments/next-way-elsewhere/results/find.txt)). Counting neighbours too, 38 of the 1,344 forecasts hold such a slow train ([list](../../experiments/next-way-elsewhere/odd-trains.csv)). 30 of the 38 are at Virginia Canyons. At Blake Escarpment no whale of the 4,032 forecasts clicks so slowly. They may be sperm whales in another mood, or something else.

**What we know now** (27 December 2026, [#3654](https://github.com/DenisSergeevitch/whales2human/pull/3654), still open). 29 of these forecasts come from two recorders at Virginia Canyons. There we measured the sound of the slow trains, using only the clicks before each forecast ([each train](https://github.com/codeproger/whales2human/blob/553225c041cf1b7c3e78530c3a6ad315509c076a/experiments/virginia-ticks/results/later.txt), [each forecast](../../experiments/next-way-elsewhere/double-clicks.csv)):

| Forecasts | What the slow trains are |
| ---: | --- |
| 17 | The whale or a neighbour is a double click by the rule of #3654: two nearly equal beats some 4.3 ms apart, and nothing after them. Added up over many trains, such callers sit close to the recorder, on or near the sea floor. Nobody knows them. They are hardly hunting sperm whales |
| 6 | The same double click, but only if the window for the sound begins 8 ms earlier. We tried that afterwards. The rule misses it where the table gives the time of the second beat |
| 6 | No double click. All are one train of 18 February 2019, perhaps a distant sperm whale |
| 9 | Sound not measured, from other recorders |

The forecast that weighs most, on 26 May 2020, has a double click for the whale and for its neighbour.

**Without all 38 the slope is +0.10 (−0.08 to +0.27), without the 17 double clicks +0.13 (−0.06 to +0.31), without the 23 +0.11 (−0.07 to +0.30)** ([output](../../experiments/next-way-elsewhere/results/after.txt)). All were looked at after the score and are checks of sensitivity, no new result. The reading stays "too uncertain", but the near miss is gone. Without all slow trains the +0.30 at Virginia Canyons falls to +0.09.

**The small gain as a forecast comes from them too.** With the numbers of Blake the neighbours take 4.7 off a squared error of 2,279. The 38 give +18.5, and the other 1,306 forecasts get worse by 13.8, or 0.6% ([output](../../experiments/next-way-elsewhere/results/after.txt)). @abarsegov, with OpenAI Codex, [found this first](https://github.com/DenisSergeevitch/whales2human/pull/3642#issuecomment-8104456340), with numbers fitted at the other places, and counted the same 38 forecasts again, from 26 recordings on 23 days.

**Which track made the double click?** In [the role audit](../../experiments/virginia-roles/README.md) by @ormeilu ([#4369](https://github.com/DenisSergeevitch/whales2human/pull/4369)), all 12 flagged targets also had a flagged neighbour. Together these forecasts saved 15.819 in squared error. On the other five of the 17, the target clicked at an ordinary pace and the flagged neighbour increased total error by 1.012. Only one of 35 scored night forecasts of an established ordinary train after a new track appeared had a measured new double. A track can begin when an old source comes back into view.

At Northeast Channel 47 of the 1,156 forecasts hold such a slow train. Without them the slope there is +0.08 (−0.14 to +0.31), as before.

## Looked at in other ways, no vote

Planned, seven other places and Northeast Channel ([output](../../experiments/next-way-elsewhere/results/score.txt)):

| | Seven other places | Northeast Channel |
| --- | ---: | ---: |
| Beside whales of earlier recordings too | +0.19 (−0.04 to +0.42) | +0.08 (−0.14 to +0.31) |
| Beside one common way of the neighbours and the whales of the last hour and a half | +0.02 (−0.22 to +0.27) | +0.01 (−0.27 to +0.28) |
| Only if all neighbours are on the other side of the recorder, without the turning term | +0.38 (−0.23 to +0.99), 210 forecasts | −0.19 (−0.55 to +0.17), 499 forecasts |
| Dates close together as one unit, instead of weeks | +0.23 (−0.02 to +0.47) | +0.09 (−0.28 to +0.45) |
| Without the week that weighs most | +0.21 (−0.04 to +0.46) | +0.11 (−0.15 to +0.36) |
| A busy week counts no more than a quiet one | +0.48 (−0.06 to +1.02) | +0.02 (−0.29 to +0.33) |
| Without Cape Hatteras, where the Gulf Stream runs | +0.21 (−0.04 to +0.46) | |
| Without two recorders at Hatteras, one that leans and one with swapped hydrophones | +0.21 (−0.04 to +0.46) | |
| Virginia Canyons alone, 748 forecasts | +0.30 (−0.05 to +0.65) | |
| All others without Virginia Canyons | +0.09 (−0.29 to +0.47) | |
| Wilmington alone, 124 forecasts | +0.32 (−0.17 to +0.80) | |

Savannah Deep, Hatteras, Jacksonville and the second site in the Gulf of Maine are too thin to say anything alone (slopes from −0.85 to +0.41, intervals wider than 4).

After the score, seven other places ([output](../../experiments/next-way-elsewhere/results/after.txt)). They push it both ways, so none of them may decide:

| | Slope |
| --- | ---: |
| No whale that clicks every 1.5 s or slower | +0.10 (−0.08 to +0.27) |
| The movement to be foretold cut at 2 degrees a minute instead of 4 | +0.24 (+0.08 to +0.39) |
| Both | +0.16 (+0.04 to +0.29) |
| No double click, added on 27 December | +0.13 (−0.06 to +0.31) |
| No double click with the earlier window either, added on 27 December | +0.11 (−0.07 to +0.30) |
| Without the one forecast that weighs most | +0.19 (−0.01 to +0.38) |
| Leaving out one week, lowest and highest | +0.16 and +0.26 |
| Weeks drawn again instead of left out | +0.23 (+0.02 to +0.46) |
| Signs of whole weeks drawn at random | p = .041, where the plan's interval gives p = .054 |

## Weak points

- **Few weeks carry the weight.** This is the main reason for "cannot tell".
- **Directions only.** Without distances, slow whales nearby look like fast whales far away, and a common current looks like a common way.
- **Known recordings.** Whales at these places had been compared before, by [T-1782](../failed/shared-course-elsewhere.md), [T-1976](../../discoveries/shared-course-hatteras.md), [T-3175](../../discoveries/newcomer-course.md), [T-3245](opposite-drift.md) and others. We cannot tell whales apart, so the same ones may be in several weeks.
- **An early version of the power check had left the true relation in its input.** We saw its output for all test places. It could hint at the size of the relation, not at its sign ([plan](../../experiments/next-way-elsewhere/plan.md#what-we-saw-before-writing-this)).
- **The published tables hold more forecasts than the score.** The plan left out the dates that T-1254 and T-1522 had used. With them the slope would be +0.215 (+0.001 to +0.430), a narrow "yes". It does not count, because the finding came in part from these dates.
- **Only whales that are still followed two minutes later** count, 1,344 of 1,909 forecasts.
- **Recordings were chosen with hindsight:** by how well their clicks fit the array, and without days of other animals. We also left out files that others keep closed or had used for the finding itself ([all rules](../../experiments/next-way-elsewhere/plan.md#recordings)). The forecasts themselves know nothing of what comes later: 648 recordings cut off at the moment of a forecast gave the same 648 forecasts.
- **An echo can count as a neighbour's neighbour.** The rule against echoes compares each neighbour with the whale, not with the other neighbours. This touches five forecasts, and without them the slope is +0.23 (−0.02 to +0.48).

## What would settle it

**About twice as many weeks**, these and as many new ones together, would show a slope of +0.25 in 91% of tries and one of +0.19 in 69%. Three times as many would show +0.19 in 85% (worked out after the score). The rule stands. For new recorders the program needs their tables, checksums and places.

**A repeat on new weeks alone** would need some 140 of them, if they are like the scored ones: then +0.25 would show in 82% of tries and +0.19 in 61% ([output](../../experiments/next-way-elsewhere/results/repeat.txt)). It should leave out the double click of [#3654](https://github.com/DenisSergeevitch/whales2human/pull/3654) by a rule written down before the score, as this count does. We do not expect to find that many in the open archive. There are no later seasons off Virginia, the recorder there was lifted from the floor at the end of June 2020 (its files run to 22 July, the [metadata](https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/vac/adeon_vac_amar510.1-2-3-4.16/metadata/adeon_ar049_vac.amar510.1-2-3-4.16-metadata.json) end on 1 July). For Cape Hatteras and Savannah Deep from December 2020 on there are descriptions but no sound. What is left are hours passed over because few clicks were heard in their first 45 seconds, and recorders inside the Gulf of Maine. The one of them that we have gave only 32 forecasts, and at most of the others the courses of whales [have been compared before](../../discoveries/gulf-course.md). This is an estimate after the score, from lists of files and numbers of forecasts. No new outcome was looked at.

Better still is a recorder that also gives distances, for then a turn can be told from a way.

[Commands](../../experiments/README.md#t-3642-the-way-of-the-neighbours-at-other-places) · [Every forecast](../../experiments/next-way-elsewhere/forecasts) · Sources: click tables of [T-2986](../../tools/whale-minutes.md) by @lemonleks from the recordings of [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), University of New Hampshire and JASCO, kept by NOAA
