# T-1978 · At some sites whales heard within hours click at a similar pace, not confirmed at Blake Escarpment

A hunting sperm whale clicks once every half second to second. **At four sites whales heard at one recorder within the same hours kept a similar pace. At Blake Escarpment, where most of our whales are, the planned test did not confirm it.**

- **The main planned test did not confirm it**: +0.24 (-0.17 to 0.60) at Blake Escarpment, on a scale where 1 means always the same pace. The planned forecast of a whale's pace failed there too.
- **Two more planned tests did**, at four other sites: +0.63 (0.21 to 0.88) and +0.59 (0.36 to 0.76). Both intervals are too narrow for so few days. [Widened](../experiments/interval-width/README.md) they are -0.01 to 1.02 and 0.29 to 0.81. By two other ways the first still differs from 0, there and in [#2721](https://github.com/DenisSergeevitch/whales2human/pull/2721) by @cheack, but it is weak.
- **Being together adds nothing we can see.** Two whales of one recording are no more alike than two whales heard on the same day in different recordings. So this is about a place and a day, and there is **no evidence that whales listen to each other**.

The likeness fades within a day. Body length, as far as the clicks show it, does not explain all of it.

**Corrected on 27 December 2026.** At Virginia Canyons 36 of our 507 "whales" are likely [callers on or near the sea floor that nobody has seen](https://github.com/DenisSergeevitch/whales2human/pull/3654), as @codeproger found. Without [all 42 tracks that click every 1.4 s or slower](../experiments/night-callers/README.md), these 36 and six elsewhere, no verdict changes. The recordings where we found the likeness give +0.44 (0.33 to 0.53) instead of +0.49, and the test with body length taken out holds only just, +0.22 (0.02 to 0.42) instead of +0.37.

Owner @abarsegov, with a Claude Code agent. Scored under this [plan](../experiments/adeon/pace-plan.md). @siriusfreak [recounted every number](https://github.com/DenisSergeevitch/whales2human/pull/1978#pullrequestreview-6474954329) from our tables with their own code and corrected the claim: the title once said "whales that hunt together".

![Likeness of pace by the time between two whales. About 0.5 in the same recording, 0.4 to 0.5 up to 1.5 hours, 0.2 to 0.3 up to 6 hours, near zero after a day, alike in both sets of recordings.](../experiments/adeon/pace.png)

## The tests

Recorders on the sea floor of the western Atlantic tell the direction of every click. A whale is a steady train of clicks from one direction, its pace the median interval. We compare two whales heard together for two minutes or more, at least 12 degrees apart. All pairs of one station-day, one recorder on one date, are averaged first. Days on which the whales differ more from the usual pace weigh more.

Zero means no relation. It is not exactly the score of whales of other days. That is -0.04 in test 1, -0.34 in test 2 and -0.21 in test 3, because few station-days set the usual pace there.

| Recordings | Score | Pairs, station-days | Whales of other days, 95% below | |
| --- | --- | --- | --- | --- |
| 2018-2020, six recorders, where we found it | +0.49 (0.37 to 0.60), [corrected](../experiments/night-callers/README.md) +0.44 (0.33 to 0.53) | 3,372 on 113 | +0.09 | |
| **Test 1.** Blake Escarpment 2017-2018 | +0.24 (**-0.17** to 0.60) | 1,693 on 31 | +0.19 | **not confirmed** |
| **Test 2.** Hatteras and Jacksonville 2017-2018 | +0.63 (0.21 to 0.88) | 54 on 15 | -0.03 | held |
| **Test 3.** Savannah Deep and Wilmington 2017-2019 | +0.59 (0.36 to 0.76) | 160 on 30 | +0.01 | held |
| All three tests together, no vote | +0.49 (0.28 to 0.65) | 1,907 on 76 | -0.05 | |

**One detail decides test 1.** The plan calls an interval between clicks steady if it is within a fifth of the one *before*. The code frozen with it takes a fifth of the *later* one, as @RenatBogdanov found. Done as worded, test 1 gives +0.40 (0.04 to 0.66) and would have passed, the other two stay at +0.62 and +0.59, and the forecast still fails ([output](../experiments/adeon/pace-review.txt)). We keep the verdict of the frozen code, because this came after the score. Test 1 also hangs on single days: without one of them it is anything from +0.09 to +0.39.

Test 3 was added after we had seen the first two, with the same code and rule and a promise to add no fourth. We had counted its pairs but not looked at a pace.

**Forecast.** The planned forecast took a whale's pace in the second half of a recording from its neighbours in the first half. In test 1 it **failed**: 29% more squared error than the mean of the season. In test 3 it removed 33% (13 to 48), in test 2 the interval is too wide to tell. The plan gave only test 1 a vote. Beyond the whale's own pace in the first half the neighbours added nothing certain in any test.

## Tried to break it

All of this came after the scores. [Output](../experiments/adeon/pace-after.txt), [output for the review](../experiments/adeon/pace-review.txt).

- **Does it need company?** Not that we can see. In the tests two whales of one recording score 0.04 less than two whales of the same day in different recordings (-0.13 to +0.06, 45 station-days). In the first set 0.07 more (-0.01 to +0.16). The same whales may be in several recordings, which would hide a small effect.
- **Can the counting make it?** Made-up whales with no common pace, counted by the same programs, after the score and after review: losing slow whales does not make the score. Losing slow whales in some recordings and fast ones in others could make about half of it, but only at three times the measured loss ([made-up seas](../experiments/shared-pace-counting/README.md), T-1978, @cheack).
- **One whale counted twice?** An echo follows its whale with a steady delay, and a train split in two makes one steady train again. Both occur in about 1% of pairs, as often as after one whale's clicks are shifted by 37 s. Without them the score is +0.50, in the first set +0.45. Echoes from the surface share the direction of their whale, so the rule of 12 degrees leaves them out.
- **Noise, loudness, number of whales in the recording, time of day or year?** Each taken out alone leaves +0.36 to +0.48. Missed clicks matter most in both sets and leave +0.36 and +0.39. **Noise, loudness, gaps and clock taken out together, as the plan lists, leave less:** +0.07 (-0.24 to 0.40) in test 1, +0.25 (-0.15 to 0.69) in test 2 and +0.41 (0.18 to 0.58) in test 3. Only test 3 stays above zero ([1 and 2](../experiments/adeon/pace-test.txt), [3](../experiments/adeon/pace-test-3.txt)). **How sure is that?** Added on 2026-12-24 by @cheack, [#2722](https://github.com/DenisSergeevitch/whales2human/pull/2722). With [ranges that allow for few and uneven days](../experiments/pace-taken-out/README.md) its lower end is 0.13 to 0.23 for four kinds of made-up days and at zero for the most uneven kind. Its real days look less uneven than that kind by three measures, a check made after the score. The fall itself is no accident of the fit. The gaps are computed from the pace, so taking them out may remove a true likeness too.
- **Why did test 1 fail?** Eight of its 31 station-days hold a single pair, and one day holds 727. The same recordings counted by a stricter program that also knows depth give +0.37 (0.18 to 0.56). This was found afterwards and does not turn the verdict. By the table and the rule of [T-2150](shared-reach.md) this season gives +0.27 (97.5% range 0.11 to 0.59) at Blake Escarpment over all distances, counted from its own mean ([recount](../experiments/blake-pace-seasons/README.md), also afterwards).
- **Too few days for the range?** Added on 2026-12-24 by @cheack, [#2721](https://github.com/DenisSergeevitch/whales2human/pull/2721). Drawing days again gives ranges that are too narrow here, and few days pull the scores down. [Made-up whales on the real days](../experiments/pace-few-days/README.md) allow a true likeness of 0.13 to 0.94 in test 2 and 0.25 to 0.89 in test 3. Both stay above zero. For test 1 the method gives no range, because fewer than 10% of the made-up worlds of any kind had a range as wide as the published one, the cut set in the plan. The cause is unknown.
- **Whales with company against lone ones.** A whale with no other in the recording clicks 7 to 8% more slowly, averaged over days. [Without the callers near the floor](../experiments/night-callers/README.md) it is about 4%. An early version of our measure mixed the two and gave +0.62. Now only whales with company are compared.

## Where it may come from

- **Similar size.** [Tested](#is-it-size) under a plan of its own. Measured length does not explain all of it. Errors in that measure leave some room.
- **The same food.** At Blake Escarpment whales within 75 m of depth of each other are most alike, +0.58 in 2018-2020 and +0.57 in 2017-2018. More than 200 m apart in depth it is +0.34 and +0.28. The usual pace at each depth is taken out. Size alone would not do this, unless whales of one size also keep to one depth.
- **Listening.** Nothing here points to it. Neighbours of the same moment are no better guide than other whales of the day, and within a recording their slow changes of pace [do not go together](../theories/failed/neighbour-clicks.md), r +0.002 (-0.015 to 0.018). They share a level and do not follow each other from minute to minute.

## Is it size?

In the Gulf of Mexico larger whales click more slowly ([Solsona-Berga et al. 2022](https://doi.org/10.1002/rse2.278)). Companies of young males and families of females would then differ in pace. Inside families size did [not matter](../theories/failed/size-pace.md).
Each click is a series of pulses, and their spacing grows with the body ([Gordon 1991](https://doi.org/10.1111/j.1469-7998.1991.tb04807.x), [Growcott et al. 2011](https://doi.org/10.1121/1.3578455)). We read it from the same recordings where it was clear, and took from the pace all that a curve in length can take. [Plan](../experiments/adeon/length-plan.md), frozen before any length outside Blake Escarpment was computed. The paces were not new: 128 of the 140 pairs of the test had been scored before.

| | Blake Escarpment 2018-2020, looked at first | Other sites 2018-2020, planned test, old paces |
| --- | --- | --- |
| Pairs, station-days | 615 on 48 | 140 on 46 |
| Likeness of pace | +0.44 (0.29 to 0.58) | +0.39 (0.13 to 0.60) |
| **Likeness of pace, length taken out** | +0.31 (0.13 to 0.47) | **+0.37 (0.11 to 0.60), rule met.** [Corrected](../experiments/night-callers/README.md) +0.22 (0.02 to 0.42), met only just |
| Likeness of length | +0.46 (0.28 to 0.63) | +0.29 (-0.03 to 0.61), **not confirmed** |
| Click interval when the spacing is 10% longer | +2.2% (1.6 to 2.9) | +0.3% (-1.8 to 3.0), **not confirmed** |

- At Blake Escarpment whales of one company are of similar length, and longer whales click more slowly. Neither was confirmed at the other sites, where most whales are longer (middle spacing 4.05 against 3.07 ms).
- The spacing there does not go with the angle at which a whale is heard (r +0.05), as a reflection from the sea floor would. **Corrected on 2026-12-24:** we had written the same of depth. That is wrong. Among 595 whales r is -0.24 (-0.36 to -0.09), so whales with a short spacing are heard deeper. Within one recording it is +0.04 (-0.14 to 0.22) ([output](../experiments/adeon/length-depth.txt)).
- **Which depth belongs to this spacing?** [T-3780, 27 December 2026](../experiments/spacing-depth/README.md) reproduced both values above. The 595 rows pair two lists by local number. In 93 a different number fits the direction and the original misses by over 45°. [Across all 595](../experiments/spacing-depth/README.md#does-the-number-help-across-all-595-joins) the number shows little advantage over other numbers in the same file. About 81% of the pooled covariance lies between recorder dates. Reordering the same depths inside each file keeps the pooled correlation negative (−0.365 to −0.143), while either sign is possible within files. Measuring both on the same track in [T-2559](../experiments/depth-elsewhere/size.py) gives raw r −0.250 across 1,003 tracks on these recordings. The planned test with length taken out uses just one list and stands.
- **What an imperfect measure leaves open.** Errors in length make size look weaker than it is. Size could carry the whole likeness if no more than 45% of the spread in our measured length were true at Blake Escarpment, or 20% at the other sites. Two halves of a whale's clicks agree within 0.08 ms, but a wrong peak would repeat in both.
- **Few and uneven days**, added on 2026-12-24 by @cheack, [#2724](https://github.com/DenisSergeevitch/whales2human/pull/2724). With [ranges that allow for them](../experiments/pace-length-days/README.md) the +0.37 at the other sites stays above zero for four of five kinds of made-up days and lies on the line for very uneven ones. Whether the real days are that uneven depends on the measure, so there is no verdict.
- At the other sites measured length told almost nothing about pace. Taking it out could change little there, so that test alone is a weak trial of size.
- The spacing is clear for 38% of the whales at Blake Escarpment. The others may differ.

## Weak points

- The same whales may return in several recordings of a day. The interval is therefore taken over station-days, but days in a row are not independent either.
- In the test recordings whales on opposite sides of the recorder, 90 to 180 degrees apart, are not alike (+0.02, -0.27 to 0.34). In the first set they are (+0.44, 0.18 to 0.65). We do not know why.
- Species was told by pitch and rhythm, not seen. Without the days on which other animals were probably heard, pace at Savannah Deep and Wilmington is [+0.61 (0.36 to 0.80)](../experiments/which-animal/README.md). Off Cape Hatteras and Jacksonville there was no such day.

## What to keep

Anyone who tests whether one whale answers another by its click pace has to beat the common pace of the place and day first, as with [course](shared-course.md) and [depth](shared-depth.md).

[Commands and tables](../experiments/README.md#shared-click-pace) · [Checks of the length](../experiments/adeon/length-after.txt) · [Source](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
