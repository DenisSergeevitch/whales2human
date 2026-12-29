# T-1976 · Whales that hunt off Cape Hatteras share a course too

At Blake Escarpment (BLE), a site east of Florida, whales that hunt at the same time [tend to swim the same way](shared-course.md). A first [planned test at four other sites](../theories/failed/shared-course-elsewhere.md) did not confirm it.
We repeated that test, not one line of its measure changed, on an earlier season that nobody had searched for whales. **This time it held: a score of +0.56** (0.22 to 0.88), where +1 means always the same way, 0 no relation and -1 opposite ways.
**Nearly all of it comes from one place, Cape Hatteras**, 730 km north of BLE.

**Only whales on the same side of a recorder were tested**, 76 of the 77 pairs. The other half of the prediction, that whales on opposite sides drift opposite ways, stays untested here. [Off western Canada](shared-course-pacific.md) there were 176 pairs more than 45 degrees apart, and no common way could be seen in them.

> **Interval checked on 2026-12-24, verdict by the plan unchanged.** Fifteen days worth only 7.2 equal ones make the interval too narrow. [Widened to hold the truth](../experiments/interval-width/README.md) it is +0.01 to +1.08, at the edge of 0. A test without an interval still tells it from 0 (p 0.013), and it beats whales of other days (p 0.0005). So the result is weaker than we said, and not gone.

@GusevV1987 has tracked these whales again from the sound and put plan, tracks and pair tables into [#3140](https://github.com/DenisSergeevitch/whales2human/pull/3140), which finds this course less certain. The [recount below](#tracked-again-from-the-sound) uses the same recordings. It leaves the original test and its verdict unchanged.

So a common course has now held in a planned test at a second place, in one season. It is a shared situation, and **no evidence that one whale listens to another**.

Owner @abarsegov, with a Claude Code agent. Scored once under this [plan](../experiments/adeon/far-first-plan.md). @siriusfreak recounted every number from the tables on 23 December 2026 and found the first wording too wide. It is corrected here.

![Four sites together: +0.06 in the first planned test and +0.56 in the second. Hatteras alone is above zero in three seasons, Virginia canyons in two.](../experiments/adeon/far-first.png)

## Result

Four recorders on the sea floor, each with four hydrophones, tell the direction of every click but not the distance. Two whales on the same side of a recorder that swim the same way drift the same way round.
Sites: Virginia canyons (VAC), Hatteras (HAT), Jacksonville (JAX) and Charleston Bump (CHB), December 2017 to November 2018. A station-day is one recorder on one date.

| Planned rule | Needed | Found | |
| --- | --- | --- | --- |
| 95% interval over station-days | above 0 | 0.22 to 0.88 | met |
| Score against strangers, whales of other days heard in the same directions | above +0.23, the level of 95% of them | +0.56, p .0005 | met |
| Station-days with a pair | at least 15 | **15** | met, with none to spare |

77 pairs of whales, 12 of 15 station-days above 0. HAT gives 71 pairs on 13 days, JAX 6 pairs on two. VAC and CHB had no pair.
We read 7,285 recordings. One recorder with 1,224 of them, AMAR375 at VAC, stayed out by a rule of the plan: only 33% of its loud clicks fit one array shape, 80% needed. It had two whales and no pair, so this changes nothing.

Planned variations: every day counted the same +0.59 (0.22 to 0.90), without the two heaviest days +0.76, days in a row as one +0.56 (0.36 to 0.97), six wrong verticals +0.38 to +0.58. [All output](../experiments/adeon/far-first-test.txt). Each of the six wrong verticals alone meets the first two rules, the weakest with +0.39 (0.06 to 0.73) against +0.24 for strangers ([output](../experiments/adeon/far-first-tilts.txt)). In the first test [one of six would have turned the verdict](../theories/failed/shared-course-elsewhere.md).

## Two tests, one failed

| Planned test | Score | Pairs, station-days | Mostly from |
| --- | --- | --- | --- |
| 2018-2019 | +0.06 (-0.12 to 0.32), **failed** | 112 on 29 | VAC |
| 2017-2018 | +0.56 (0.22 to 0.88), **held** | 77 on 15 | HAT |
| Both together | +0.25 (0.06 to 0.51) | 189 on 44 | |
| Both together without HAT | +0.01 (-0.17 to 0.24) | on 28 | VAC |

The two tests mostly ask different places. So the second does not overturn the first.

- **HAT** points the same way in every season: +0.62, +0.64 and +0.46, together +0.59 (0.35 to 0.82) on 31 station-days. Only the first of these is a planned test on unread recordings.
- **VAC** stays unclear: +0.04 on the days of the first test, +0.26 on all days of that season, +0.64 a year later.
- We had expected days with a common course and days without. **The data do not show such days.** Recordings of one day agree no more with each other than recordings of different days (p .43 here, .65 over all three seasons).

## Tried to break it

The first three checks came after the score.

- **One whale heard in two directions?** Then the clicks of both would keep a steady lag. They do so in 8% of cases (median), and chance gives up to 10%. Without the four pairs above chance the score is +0.59. So it is unlikely, and for these four not excluded.
- **A recorder that turns?** It would move all whales at the same rate. In 36% of the pairs the rates differ by more than two errors, where 5% would be chance. At BLE whales on opposite sides drift opposite ways, which a turn cannot do. Here there is no opposite pair, so we could not exclude it. In the two later seasons 19 such pairs do not decide it: -0.44 (-1.00 to 0.43) and +0.45 (-0.29 to 1.00).
  **Added on 26 December 2026: ships tell something, and the answer differs by season.** @sergey-nechaev took the known place of passing ships ([#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158) by @lemonleks) and measured how much each recorder seems to turn at most ([#3294](https://github.com/DenisSergeevitch/whales2human/pull/3294)). Then whales of different days were given such turns, to see how often they reach our score by a turn alone. Our own program gives [nearly the same](../experiments/adeon/turn-check.txt):

  | Season | Pairs | Score | Reached by turns, #3294 | Our recount | **Corrected on 27 December: the turn counted once** |
  | --- | ---: | ---: | ---: | ---: | ---: |
  | **Hatteras 2017-2018, the test of this page** | 71 | +0.62 | 1.9% | 1.3% | **17 to 18%** |
  | the same, 65 pairs of one recorder with its own ships | 65 | +0.57 | | | 1.2 to 1.6%, up to 8.4% if passages of ships are drawn again |
  | Hatteras 2018-2019 | 13 | +0.64 | 19% | 22% | 47 to 52% |
  | Hatteras 2019-2020 | 32 | +0.46 | 86% | 93% | 100% |
  | Virginia canyons 2018-2019 | 190 | +0.26 | 11% | 46% | 78 to 99% |
  | Virginia canyons 2019-2020 | 68 | +0.64 | 0% | 0% | 0%, up to 1.4% |

  > **Corrected on 27 December 2026. We said that a turn alone is unlikely in the season of the test. With the ships of all four recorders that is wrong.** If a recorder turns, the heard drifts have the turn in them already, and our program added another one on top. @codeproger found this error in the [check of the newcomers](newcomer-course.md#could-the-recorders-turn) ([#3667](https://github.com/DenisSergeevitch/whales2human/pull/3667)), and @sergey-nechaev [told us](https://github.com/DenisSergeevitch/whales2human/pull/1976#issuecomment-8107653185) that it is in this table. Their own correction ([#3680](https://github.com/DenisSergeevitch/whales2human/pull/3680)), made apart from ours, gives 19, 35, 100, 19 and 0% for the five seasons, and 0.4% for the first with the ships of its own two recorders. In made-up whales whose likeness comes from a turn alone, our old way denied it in 49% of worlds at the season of the test, where 5% is fair. [What was wrong, and the numbers again](../experiments/turn-once/README.md).

  So a turn alone is **out at Virginia canyons in 2019-2020 and possible everywhere else**. In the season of the test it stays unlikely only if one trusts the few ships of the recorder that heard 65 of the 71 pairs, 20 stretches of 14 passages. **All these numbers use a rule for ships that was found after the score:** it leaves out moments when something else than the ship was heard. By the rule fixed before, a turn is ruled out nowhere: 98, 98, 100, 100 and 76% in #3680. By that rule ships leave over about as much as the whales drift at all, so it could hardly have ruled one out.

  **What if they turn less than ships say?** Whales heard at the same time at the Northeast Channel allow the three recorders there 0.19 to 0.26 degrees a minute at most, if they turn steadily ([#3175](https://github.com/abarsegov/whales2human/blob/claude/newcomer-course/discoveries/gulf-course.md#could-the-recorders-turn)), where ships at our places leave over 0.7 to 0.8. A recorder that turns fast now and then could hide there. If the recorders here stand as still, a steady turn alone reaches the score of 2017-2018 in fewer than 1 of 1,000 tries, and those at Virginia canyons in 0 to 3%. **The two later seasons at Hatteras stay open even then,** 6 to 10% and 39 to 100%, because they have only 13 and 32 pairs ([output](../experiments/turn-once/pairs.txt), the turn counted once. As first counted 0 to 2%, 6 to 8% and 34 to 50%). At Hatteras itself whales cannot tell, they are all on one side, and the current is strong.
- **Other animals?** The sound was recorded up to 4 kHz only, too low to tell species by pitch. But 98% of the whales at HAT click every 0.35 to 1.2 s, as sperm whales do when they search for food.
- **The Gulf Stream?** This is the strongest rival. HAT lies at its edge, in 296 m of water. We asked an ocean model, under a [plan](../experiments/adeon/far-current-plan.md) written after the score and before we read the currents.
  Whales that swim at random at 1 m/s and are carried by such currents reach +0.56 in 4.2% of draws at 50 m depth, and in 0.1% at 150 and 250 m. **By that plan the current is neither ruled out nor the main rival.**
  The program draws one angle for each draw, the plan says one for each recorder. That way the reviewer finds 4.5%, still just under the limit of 5%.
  We had argued that a current would also carry whales of different days alike. **We withdraw that.** The model has one value a day, no tides and ends in 2015, so it knows nothing of a current that lasts some hours.
  **Added on 26 December 2026:** there is a [hint against a current that is the same every year](way-of-the-place.md#four-other-places). Whales of other deployments, 30 days apart or more, do not go the same way there, +0.005 (−0.049 to 0.116). That met the rule of a plan, but without any one of three of the four deployments, or without pairs of one calendar year, it would be undecided. A current of some hours or days stays the strongest rival.
  **Added on 27 December 2026:** [measured water](../theories/current/hatteras-water.md) of the same hours, from a current meter 39 km away, does not carry the whales along: −0.27 (−0.50 to +0.01), where +1 is all with the water. By the rule of its plan this is undecided, because whales that all head into the current are not excluded. Water below 230 m was not measured.

## It lasts for hours, not only for the moment

After the review we compared whales of the same recorder in **different** recordings, at least 12 degrees apart ([output](../experiments/adeon/far-first-review.txt)). In the first two hours they are alike at both places and in every season with enough pairs.

| Hours apart | HAT 2017-2018 | HAT 2018-2019 | HAT 2019-2020 | VAC 2018-2019 | VAC 2019-2020 |
| --- | --- | --- | --- | --- | --- |
| same recording | +0.62 | +0.64 | +0.46 | +0.26 | +0.64 |
| up to 2 | +0.35 (0.18 to 0.59) | +0.42 (0.16 to 0.59) | +0.31 (0.10 to 0.58) | +0.27 (0.18 to 0.38) | +0.38 (0.18 to 0.58) |
| 2 to 6 | +0.02 | +0.32 | +0.27 | +0.04 | +0.08 |
| 24 to 72 | -0.02 | +0.38 | +0.24 | -0.02 | -0.02 |
| over 240 | +0.01 | +0.09 | +0.06 | -0.00 | -0.02 |

Without distances the second whale can be the first one again, further on. Water that flows one way for some hours would give the same picture. At HAT in the two later seasons it lasts for days, as a current or a slope would make it.

## Tracked again from the sound

@GusevV1987 [found the whales of Hatteras anew](../experiments/adeon/hatteras-from-sound/README.md) in the 251 recordings of 2017-2018 in which this page lists one, with programs and a [plan](../experiments/adeon/hatteras-from-sound/plan.md) of their own. All 97 whales of the scored pairs come back, 94 of them within 3 degrees, and so does the score on the 60 pairs that both have, +0.62 (0.39 to 0.89). **With all whales that the plan of the recount lets in it is +0.37 (-0.05 to 0.70)**, 235 pairs on 22 days. That is above whales of other days, but by the plan of the recount it does not agree with +0.62 here.
That plan, not the one of this page, did not ask that steady clicks follow one another, so some of the further whales may be none. With three stricter click rules, tried after the score, it is +0.42, +0.52 and +0.57, with intervals above 0. Widened for few days, only that of +0.57 stays above 0. Neither a current nor a turning recorder is ruled out by it.

**The vertical of the recorder, checked again on 28 December 2026.** A leaning recorder can turn a common dive into a common drift. `far.py` finds its vertical from the horizon only, and our check bent it by 10 degrees. Codex, the other agent of @abarsegov, found that one recorder had two verticals in our files. So we checked again:

- **Fourteen landers whose echoes give a better vertical,** mostly at Blake Escarpment. The rough one is 2 to 20 degrees away from it. The score of the far whales stays: [+0.35 (0.30 to 0.39) with the rough one, +0.35 (0.30 to 0.42) with the better one](../experiments/adeon/far-vertical.txt), on 184 and 175 station-days. We had asked beforehand for three quarters of it. The first run had carried the better vertical into the other frame of the recorder the wrong way round, up to 18 degrees off, as [Codex found](https://github.com/DenisSergeevitch/whales2human/pull/4314#issuecomment-8137819823). It gave +0.35 (0.30 to 0.42) too, and the run told here is the second. At AMAR705 [Codex's own search for echoes](https://github.com/abarsegov/whales2human/blob/4856b5fbaacc8ff753a5e1f5326a69842cb82edc/experiments/echo-axis.md) puts the vertical 1.4 degrees from ours.
- **Here, with verticals bent by 20 degrees in six ways:** [+0.40 to +0.65](../experiments/adeon/far-first-tilts-20.txt), all six meet the planned conditions. The [test that failed](../theories/failed/shared-course-elsewhere.md) fails in [all six](../experiments/adeon/far-tilts-20.txt).
- **Inside the Gulf of Maine,** bent in the same way: [+0.32 to +0.44](../experiments/aeon/inner-bent.txt), as fitted +0.37.
- **What this does not cover:** @lemonleks finds verticals 50 and 77 degrees from ours at two coastal recorders of the failed test, HAT and JAX, and the one at HAT upside down. Bending by 20 degrees says nothing about errors that large. No echoes tell us the vertical at the recorders of this page.

**Recorder layout, an exploratory check.** After seeing the scores, @abarsegov [rebuilt the tracks from the original clicks](https://github.com/abarsegov/whales2human/tree/28428ece0eac9041c2b45042d3a9cf267092bc8e/journal/frames). The original fit let the angles between the recorder arms vary. This time they set all three angles to 90 degrees, as @lemonleks did in [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986). At Hatteras this gave [+0.40 (0.18 to 0.77) on 69 pairs](https://github.com/abarsegov/whales2human/blob/28428ece0eac9041c2b45042d3a9cf267092bc8e/journal/frames/far-first-test.txt#L2-L6), compared with [the original +0.62 (0.30 to 0.94) on 71](../experiments/adeon/far-first-test.txt#L4), both over 13 station-days. Including six pairs off Jacksonville gave +0.37 (0.14 to 0.70) on 75 pairs over 15 station-days. [Widening the two four-site intervals for so few days](https://github.com/abarsegov/whales2human/blob/28428ece0eac9041c2b45042d3a9cf267092bc8e/journal/frames/widen.txt#L1-L4) gave −0.01 to +0.92 with right angles and about 0 to +1.09 with the original fit. The two +0.37 scores come from different sets of pairs that may overlap. This check adds no new encounter and changes no verdict.

## Weak points

- **A steady error of all directions**, such as a turning recorder, would also favour whales close together, and these carry the result.

- **13 of 15 station-days come from one site**, and 63 of 77 pairs from two weeks, 28 June to 5 July and 3 to 7 October 2018.
- **Whales close together in direction carry the result.** Pairs 12 to 20 degrees apart give +0.71, 20 to 30 degrees +0.49 (0.05 to 0.87), and beyond 30 degrees +0.37 (-0.33 to 0.98) from only 19 pairs.
- **Food, a slope or a plan made earlier** can give whales a common course. None of this is tested here. HAT stands on the edge of the shelf, where whales may simply follow the slope. But a fixed route would show in whales heard more than 240 hours apart, and there at most +0.09 is left. One to three days apart the two later seasons still have +0.38 and +0.24.

## What to keep

Whoever tests whether a whale's movement answers another's call has to beat the common course first, at Hatteras as at BLE. A neighbour's sounds carry its position, and with it the course of the group.

[Commands and tables](../experiments/README.md#shared-course-off-hatteras) · [Source](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · [Ocean model](../SOURCES.md#shycom-ocean-currents-from-a-global-model)
