# T-3271 · After a slow click on the way up, a male hunts more on its next deep dive

**The planned test failed. On six males off Andenes in 2005 and 2010, five could be scored. In four of them the next deep dive after a slow click on the climb had more feeding buzzes than a frozen forecast from the current dive expects. Without that forecast it was three of five. The whale with most of the cases went the other way both times. Whale sign test p .125, rolled marks p .26. Not held.** No progress check moves. The caller stage stays at level 1.

**The rule had little behind it, and the test was very weak.** The data on which the rule was chosen had two gaps. The 2019 table lacks feeding marks in ten whole dives ([T-2964](https://github.com/DenisSergeevitch/whales2human/blob/main/experiments/buzz-marks/README.md)). And for 95 of the 585 development dives the climb lies outside the plots from which the slow clicks were read, so they were wrongly counted as dives without one. With both closed, the difference on the development tags falls from +0.262 to +0.099 and is no longer beyond chance (roll .22). Whales drawn from these tags then meet all conditions of the plan in 2% of draws. So the miss says little about whether there is an effect.

The question is about what the caller itself does next. A slow click is a loud single click of male sperm whales, thought to be a call ([S378O](../../SOURCES.md#s378o-male-slow-clicks)). [T-2258](../../discoveries/slow-click-hunt-over.md) found, on the same six whales, that after a slow click on the climb a male seldom hunts again *in that dive*. That is not shown to say more than his silence does, there or in [T-2759](slow-or-silent.md). Here we asked about the *next* deep dive: does it hold more buzzes than the whale's other next dives, after allowing for what the current dive already shows?

**Closest merged work.** No merged page asks this question.

- [T-2343](prior-dive-buzz.md) asked whether the feeding of one dive forecasts early feeding in the *next* one, without slow clicks. It failed. It scored 65 dive entries on eight tags, among them three of our five whales: sw05_196a (14 entries), sw10_147a (14) and sw10_149a (10). So the next dives of these whales had been studied before.
- [T-1376](../current/dive-memory.md) and [T-1567](../current/dive-memory-again.md) found that a whale's next dive resembles its last one. [T-2961](https://github.com/DenisSergeevitch/whales2human/blob/main/theories/current/s429c-dive-depth-sequence-autocorr.md), merged on 25 December, repeats it for depth and click pace on 77 tags. This is our rival. On the 15 Norwegian tags of T-1376 it was not shown, and on the six of T-2961 it is small for depth (+0.04 against +0.25 over all tags).
- [T-2258](../../discoveries/slow-click-hunt-over.md) and [T-2212](slow-click-climb.md) say that their author also tried "the next dive" on the development tags. They give no numbers.
- The guide [What tells a sperm whale's own next move?](https://github.com/DenisSergeevitch/whales2human/blob/main/theories/current/own-move-summary.md) collects what is known about such forecasts.

Owner [@aklto](https://github.com/aklto) with Claude Code (Opus 5.5; corrections of 26 December with Opus 5.6). [Plan](../../experiments/slow-click-rest/plan.md), committed locally before the six test whales were scored (`120152a72`), blind counts (`37d9b9391`), then one [score](../../experiments/slow-click-rest/score.txt). The branch was not public before the score.

## Result

A case is a dive reaching 100 m with a climbing minute (deeper than 30 m, 18 m higher than a minute earlier) and a next deep dive in the record. It is marked if a slow click falls in a climbing minute. For the test whales these are the wearer's own by angle of arrival. On the development pages they may also come from a whale nearby ([T-2212](slow-click-climb.md)). The outcome is log(1 + buzzes) of the next deep dive, if all of its minutes had usable sound. A rival fitted on the 28 development tags of 2016 to 2019 and frozen predicts it from the current dive's duration, maximum depth, climb speed over the last 3 minutes, its buzzes and the time since its last buzz. Each whale's score is the mean remainder of its marked dives minus that of its unmarked ones.

| Whale | Marked dives | Unmarked | Marked minus unmarked | Without the rival |
| --- | ---: | ---: | ---: | ---: |
| sw05_196a | 17 | 10 | **−0.391** | −0.208 |
| sw05_199a | 1 | 20 | +0.544 | +0.476 |
| sw05_199b | 0 | 15 | abstains | |
| sw05_199c | 2 | 5 | +0.256 | −0.727 |
| sw10_147a | 10 | 4 | +0.390 | +0.333 |
| sw10_149a | 2 | 21 | +0.648 | +0.595 |
| **Mean of 5 whales** | **32** | **60** | **+0.290** | **+0.094** |

The plan needed all of: 5 whales and 10 marked dives (met), mean above 0 (met), whale sign test below .05 (**.125**), rolled marks below .05 (**.26**), and a positive mean without any one whale (met, +0.200). Two conditions failed.

Checks that do not decide ([score.txt](../../experiments/slow-click-rest/score.txt)):

| Check | Whales | Mean | Up : down | Sign test | Roll |
| --- | ---: | ---: | ---: | ---: | ---: |
| Next dive, log minutes | 5 | +0.046 | 3 : 2 | .34 | .30 |
| Rival plus hours since the tag went on | 5 | +0.307 | 4 : 1 | .09 | .24 |
| Only dives outside sound sessions | 5 | +0.409 | 4 : 1 | .13 | .15 |
| Without sw05_196a | 4 | +0.460 | 4 : 0 | .06 | .18 |
| No rival, raw difference within whale | 5 | +0.094 | 3 : 2 | .38 | .49 |
| Circles placed by the clock alone | 6 | +0.562 | 4 : 2 | .11 | .07 |

The check outside sound sessions leaves out the sessions of the test whales. The reader of the 2019 table marks no session in that year, so its rival was fitted on 58 of 260 case dives of 2019 with sonar. Without them the check gives +0.406 instead of +0.409, with the same whales and chances ([after.txt](../../experiments/slow-click-rest/after.txt), part 5, post hoc).

## The development tags again, without two gaps in their data

Post hoc, 26 December 2026: [after.py](../../experiments/slow-click-rest/after.py), [after.txt](../../experiments/slow-click-rest/after.txt). It decides nothing.

**Feeding marks that the table lacks.** @sergey-nechaev found in [T-2964](https://github.com/DenisSergeevitch/whales2human/blob/main/experiments/buzz-marks/README.md), merged on 25 December, that the 2019 table ([S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)) says "no buzz" in 257 minutes in which the field team's own plots ([S300F](../../SOURCES.md#s300f-norwegian-depth-plots)) show buzzes. The [development record](../../experiments/slow-click-rest/plan.md#development-record-exploratory-all-tries) used that table. We find the same total, 141 minutes of sw19_244a and 116 of sw19_255b (T-2964: 140 and 117), with five whole deep dives on each. "Filled" puts one buzz mark in each of these minutes. Ten more such minutes on sw19_250b come from our clock, 3 s off there, and vanish by the printed one.

**Dives that the plots do not draw.** The plot of a tag often starts after its table or ends before it. On 22 of the 28 tags it leaves out minutes with sound, one in five over all tags. A slow click cannot be seen there. Our program still counted such dives as unmarked, although for the test whales the plan stops at the end of the drawn curve. **95 of 585 scored development dives have no climbing minute inside the drawing**, all of them unmarked. "Drawn" leaves them out.

| Next deep dive, log(1 + buzzes), development tags | Whales | Mean | Up : down | Sign test | Roll | All conditions met, six / five whales |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| As used to choose the rule | 20 | +0.262 | 13 : 7 | .004 | .020 | 11% / 5% |
| Filled | 20 | +0.176 | 13 : 7 | .019 | .071 | 5% / 3% |
| Drawn | 20 | +0.210 | 13 : 7 | .017 | .052 | 6% / 4% |
| **Filled and drawn** | **20** | **+0.099** | **12 : 8** | **.13** | **.22** | **2% / 2%** |
| 2016 and 2017 only | 10 | +0.155 | 5 : 5 | .14 | .22 | |
| 2016 and 2017 only, drawn | 10 | +0.096 | 5 : 5 | .23 | .35 | |

Rolls here are 200,000 random turns. The plan's .022 came from 2,000. The last column draws whales from the row and applies all of rule 8. If sound counts only inside the drawing in every step, as the plan does for the test whales, the bold row reads +0.104, 12 to 8, .13, .21 and 1% / 1%.

- **Without the gaps no try stands out.** With both closed, none of the four tries that compare dives is beyond chance. The next dive's duration comes closest (.058 and .12). The fifth try, about slow clicks at the surface, was not repeated.
- **The rival changes too.** Its weight on the current dive's buzzes falls from +0.25 to +0.06.
- **The verdict does not change.** The test whales are not in the 2019 table, and the plan stops their sound at the end of the drawn curve. With the rival refitted on filled and drawn dives they give +0.227, 3 to 2, sign test .16, roll .33. No other version in [after.txt](../../experiments/slow-click-rest/after.txt), part 3, passes either.
- The second program's dives and cases give the same development and test means, whales and sign tests (part 7).
- **One more tag could be used.** The plan leaves out sw16_131a because its plot did not fit its table. [T-2258's check](../../experiments/slow-click-hunt-over/after.txt) has since found that its time axis was misread and that it fits within 0.2 m. We did not add it.

## What a reader should believe

- **Not shown, by a very weak test.** One whale carried half the marked dives and went against the other four. Drawn from the development whales as they were used, six whales meet all conditions of the plan in 11% of draws and five whales in 5%. With both gaps closed it is 2% and 2% ([after.txt](../../experiments/slow-click-rest/after.txt), part 4). With five whales and one of them against, the sign test cannot go below .0625, so it cannot pass.
- **The lean depends on the rival.** Without it the next dive had more buzzes in three of five whales (+0.094, difference of mean log counts), with it in four of five (+0.290). Nearly all of the change comes from sw05_199c, which has two marked dives. Which part of the rival does this was not tested.
- **Units.** The 32 marked and 60 unmarked dives of five whales are not independent: consecutive dives of one whale are linked, and the buzzes of one dive are a feature of the next case. That is why the decision rests on whales (sign test) and on rolls of each whale's own sequence.
- **The rule was the best of five tries on development.** Time at the surface (the question first claimed), diving within 5 minutes after a slow click at the surface, next-dive duration, depth and buzzes. Surface time and dive start showed nothing there either: 10 to 10 whales, and 7 dives seen against 7.3 expected.
- No word, meaning or listener claim. This is about the caller's own dives.

## Limits

- **Six test whales**, the only males outside the development set that we know of whose slow clicks are public and assigned to the wearer. They were also the test whales of T-2258 (same dive, a different outcome). sw05_196a is from 15 July 2005. sw05_199a, b and c were all tagged on 18 July 2005 and may be one group.
- **Something of the test whales was seen before the plan.** About nine minutes before the plan was committed, a scratch script counted clicks and runs of long gaps between clicks, with their depths, from [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) for many males, among them sw05_196a, sw10_147a and sw10_149a. It computes no dives and no buzzes. The plan does not mention it.
- **Slow clicks are read from drawings**, by the T-2258 programs, unchanged. The [second program](../../experiments/slow-click-rest/recount.py) shares this reading, and the T-2258 bounds for the end of the drawn curve and the sound gap of sw05_199c. It was written from the plan text, reads the minute tables itself, and gets the same mean, whales and sign test ([recount.txt](../../experiments/slow-click-rest/recount.txt)). After review it also recomputes the roll chance: .2615, the same ([recount-roll.txt](../../experiments/slow-click-rest/recount-roll.txt), post hoc). Every combination of turns gives .260. Circles placed by the clock alone give a larger mean (+0.562) but still no pass.
- **A rule the plan does not state.** A minute without sound inside the case dive counts as no buzz in the rival. This touches one scored test dive, an unmarked one of sw05_199c. Without it the mean is +0.324, 4 to 1, sign test .094, roll .17: still not held.
- **Buzzes differ by table.** S148M gives a count per minute, S160W (2019, development only) presence per minute.
- The rolled marks keep each whale's number of marked dives but not their place in the day.

## Corrected after review

Three reviews, one of 25 December and two of 26 December, changed these statements. The plan, the score and the verdict are as they were.

| Earlier text | Now |
| --- | --- |
| "more feeding buzzes in 4 of the 5 whales" | More than the rival expects in 4 of 5. Without the rival 3 of 5. |
| The whole rule passes "in about a quarter", then "in only 11 to 16% of draws" | 11% with six whales and 5% with five, or 2% and 2% with both gaps closed. The 16% left out the sign test. A version of 26 December gave 5% and 3%, with only the feeding marks filled. |
| With one whale against, "the sign test cannot go below .125" | .0625. It still cannot pass. |
| The tables' difference in buzzes "only affects the frozen rival coefficients" | The missing marks of 2019 also affect which rule was chosen and how often it can pass. |
| 26 December: "On other tags the plots lack many marks that the table has" | Wrong. The plots end before the table does. Of 1,392 such minutes 1,374 lie outside the drawing. |
| All development dives without a mark count as dives without a slow click | 95 of 585 could not show one, because they are not drawn. |
| "The only males outside the development set" with public slow-click times | S2648R lists slow clicks for more males, without saying who made them. |
| #2964 and #2961 called open | Both merged on 25 December. |
| The plan: "the S300F auditors mark the wearer's slow clicks" | They may also mark a whale nearby. Only the test whales' slow clicks are assigned to the wearer. |
| The plan: "before any test whale was read" | Before any test whale was scored. Clicks and depths of three had been looked at. |
| "Allowing for the current dive makes the marked dives look better", and an earlier claim of a mechanism | Only that the lean depends on the rival. |

## Next

First a rule has to be chosen again, on the filled table and on drawn dives only. There none of our four tries with dives stands out. Then a test needs more males. [T-2258's next test](../../experiments/slow-click-hunt-over/next.md) asks for 20 or more, for its own outcome, and says that the slow-click times of six further males are not public. There is a public table with such times: [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), CC BY 4.0. [T-2648](../../experiments/click-imprint/attribution.md) read it for 44 tags, and at least 38 of them hold eight slow clicks or more. @sergey-nechaev counted them by tag in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8077534054). The label alone does not say that the wearer made the click, as T-2648 found on sw05_199a and b. The development plots have the same limit. We have not used this table. Nobody should look at the next dives of its other males before a new rule is fixed.
