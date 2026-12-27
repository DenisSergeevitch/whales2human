# T-3472 · After a slow click at the surface, a male dives again sooner: not shown, on tags used before

**Not shown.** On six male sperm whales off Andenes, Norway (2005 and 2010), 46 surfacings began with a slow click. The next dive came after 533 minutes in all, against 580 expected from the same whales' other surfacings: chance .14, 3 of 5 whales sooner. The planned rule gives NOT HELD. The CALLER stage stays at level 1.

**This is a re-check, not a new question, and the recordings were already spent** (corrected on 26 December 2026, [below](#corrected-after-review)):

- **The same owner had tried it.** Open [#3271](https://github.com/DenisSergeevitch/whales2human/pull/3271) lists two such tries on the development tags used here (28 tags of 2016, 2017 and 2019). One was the surface stay after a slow click on the climb: 10 whales longer, 10 shorter. The other was a deep dive within 5 minutes after a slow click at the surface: 7 seen, 7.3 expected, 75 cases. That second try used the same 82 marked surface minutes as our development part. #3271 dropped both and scored another question, feeding on the next dive, on the same six test whales. New here are only the longer horizon and the score on the test whales.
- **The guide says not to use these tags.** Open [#3274](https://github.com/DenisSergeevitch/whales2human/pull/3274), also by the same owner, lists the Norwegian tags of 2005 and 2010 and the plots of 2016 to 2019 as spent for slow-click questions about the caller's next move. The list is older than our plan. Even HELD would have been a result on reused recordings, not a clean pass of the check *held*.

Owner [@aklto](https://github.com/aklto). Question, rules and programs by Claude Code (Opus 5.5), corrections by Opus 5.6. The figure reader, minute tables and dive rule are by @ponikarovskii ([T-2258](../../discoveries/slow-click-hunt-over.md)). [Plan](../../experiments/slow-click-surface-dive/plan.md) in `6879ff233`, score in the next commit. Both were local, so nothing public shows the order.

## Question

Slow clicks are loud single clicks of male sperm whales, thought to be a call ([S378O](../../SOURCES.md#s378o-male-slow-clicks)). **After a slow click at the surface, does the caller start its next dive sooner?** The rival is time up and the length of the dive before, which may set both the call and the departure.

**Closest merged work.**

- The guide [T-2817](../current/own-move-summary.md) collects what foretells a whale's own next move. Its rows "Leaves the surface" and "How long it rests" cover this outcome. This page changes neither.
- Own call at the surface, then leaving or staying: [T-1577](../current/next-move.md) (off Dominica a coda says "not yet"), [T-1593](next-move-again.md) (nine more tags, could not tell) and [T-2139](coda-then-stays.md) (Azores, not held, from the same thesis as here). [T-1590](../current/surface-opening.md) (same owner) asked it of the opening of the wearer's coda and could not test it. These are codas, not slow clicks.
- Slow clicks and the caller: [T-2258](../../discoveries/slow-click-hunt-over.md) (hunting again in the same dive, same six whales; check *held* not passed), [T-2212](slow-click-climb.md) (speed of the climb, failed), [T-1870](slow-click-surfacing.md) (hydrophone, no depth) and [T-2759](slow-or-silent.md) (not shown to say more than equal silence).
- Rests: neighbouring ones are alike ([T-1376](../current/dive-memory.md), [T-1567](../current/dive-memory-again.md), not shown off Norway). Clicking at depth did not help to forecast the silence between dives ([T-2947](s429c-inter-dive-surface-pause.md)).

## Data and rule

Slow clicks: red circles of Figure V.2 in C. Oliveira's thesis ([S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins)), the wearer's own by arrival angle. Depth, buzzes and regular clicking: minute table `mtab` of [S148M](../../SOURCES.md#s148m-norwegian-minute-records). The figure is read with T-2258's code, unchanged (389 of 402 circles placed; clock shifts +10 to −30 s; curve 2.1 to 3.2 m from the table). The rule was chosen on 28 tags of 2016, 2017 and 2019 ([S300F](../../SOURCES.md#s300f-norwegian-depth-plots), [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)).

A surfacing is the run of minute rows at ≤10 m between two dives (T-2258's dive rule). Every surface minute with sound is a moment; a moment is marked if a slow click falls in it. Outcome: minutes until the first row of the next dive. For the first marked minute of each surfacing the expected value is the mean outcome at the most alike minute of each other surfacing of that whale (within 3 minutes of time up, within 0.4 in ln minutes of the dive before, same regular clicking). The cases of one whale share one pool of other surfacings, so they are not independent of each other. Chance: marks rolled along each whale's own minutes, 200,000 times; the rolls never mix whales. HELD needed chance < .05, the same direction without any one whale, and a whale-level sign-flip chance < .05.

## Result

From [test.txt](../../experiments/slow-click-surface-dive/test.txt):

| | Cases | Whales | Minutes seen | Expected | Chance | Whales sooner : later |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| **The rule** | **46** | **5** | **533** | **580.0** | **.14** | **3 : 2** |
| Time up only | 46 | 5 | 533 | 558.9 | .18 | 3 : 2 |
| Also max depth of the dive before | 46 | 5 | 533 | 582.1 | .14 | 3 : 2 |
| Also time since the last buzz | 44 | 5 | 515 | 517.2 | .21 | 3 : 2 |
| 2005 | 33 | 3 | 400 | 440.2 | .16 | 2 : 1 |
| 2010 | 13 | 2 | 133 | 139.8 | .12 | 1 : 1 |
| Without sw05_196a | 23 | 4 | 303 | 255.7 | .75 | 2 : 2 |
| Circles at their centres | 40 | 5 | 479 | 511.0 | .17 | 3 : 2 |

Each whale (cases, seen, expected): sw05_196a 23, 230, 324.3; sw05_199a 5, 35, 39.4; sw05_199b 5, 135, 76.6; sw10_147a 10, 109, 116.4; sw10_149a 3, 24, 23.4. sw05_199c has no marked surface minute. Expected minus seen without any one whale: at least −47.3. Whale-level sign-flip chance .56. **NOT HELD**: all three conditions fail.

A [second program](../../experiments/slow-click-surface-dive/recount.py), written from the plan text with its own reading of the minute table, gives the same cases, minutes and verdict ([recount.txt](../../experiments/slow-click-surface-dive/recount.txt); chance .13 with another random stream). It shares with the main program only T-2258's reading of the figure.

**All 46 cases are the first minute at the surface**, and so are 46 of the 51 marked minutes ([after.txt](../../experiments/slow-click-surface-dive/after.txt)). So the outcome is the whole surface stay, and the test asked whether stays that begin with a slow click are shorter. The development tags would have told us before the plan: 68 of their 82 marked minutes are first minutes.

## A few long stays carry the difference

Post hoc, 26 December 2026: [second_review.txt](../../experiments/slow-click-surface-dive/second_review.txt), parts 1 and 2. Nothing here decides.

Five stays last over 40 minutes: 45 and 74 on sw05_196a, 105 on sw05_199b, 42 and 137 on sw05_199c. Only the one of 105 minutes began with a slow click.

| | Cases | Minutes seen | Expected | Chance | Rolled among first minutes only | Whales sooner : later | Sign-flip |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| The rule | 46 | 533 | 580.0 | .14 | .24 | 3 : 2 | .56 |
| Without the stay of 105 minutes | 45 | 428 | 530.8 | .0475 | .007 | 3 : 2 | .19 |
| Without all five long stays | 45 | 428 | 429.5 | .21 | .46 | 2 : 3 | .44 |

- **Without the stay of 105 minutes** the planned rule still says NOT HELD, with two whales later. The functions of the second program give the same 428, 530.8 and 3 of 5. The plan does not allow taking a case out after the score. (Replaced: "428 against 572.7, chance .010, 4 of 5 whales, sign-flip .0625". That number left the stay in the expected values of the whale's other cases.)
- **Without the stays over 40 minutes the difference is gone**: 428 minutes against 429.5. Three of the five do this, since sw05_199c has no case. **The cut is on the outcome, so it cannot tell chance from effect.** Both long stays of sw05_196a are among its 5 stays without a slow click, of 28 with sound. It also hangs on the stay of 45 minutes: with a limit of 50 minutes it is 428 against 467.1, chance .034, 3 of 5 whales, sign-flip .19, still NOT HELD.
- **The count "36 of 46 surfacings were shorter than expected" is withdrawn as a lead.** The expected value is a mean, and a few long stays raise it. On sw05_196a, which gives 22 of the 36, stays with a slow click have a median of 10 minutes. The five without one that have sound in their first minute (6, 6, 8, 45, 74) have a median of 8. With the median as the expected value 20 are shorter, 18 longer and 8 equal. Without the five long stays it is 24 to 21. Stays of these whales *without* a slow click in the first minute are "shorter than expected" in 33 of 64 cases.

## What could this test detect?

Not worked out before the score, as it should have been. Post hoc ([second_review.txt](../../experiments/slow-click-surface-dive/second_review.txt), part 3) we put the marks at random places among each whale's first surface minutes and made every marked stay shorter by a fixed amount.

| Marked stays shorter by | 0 min | 1 min | 2 min | 3 min | 5 min | 8 min |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| HELD, of 500 tries | 7 | 48 | 95 | 194 | 329 | 343 |

So it would have missed a true shortening by 3 minutes more often than not. With the marks where they are, HELD was out of reach: with five whales all five must go sooner, and sw05_199b goes later because of its stay of 105 minutes. Shortening every other marked stay by up to 20 minutes leaves the rule at 4 of 5 whales and NOT HELD. **The miss is weak evidence against an effect of a few minutes.**

## Surface or end of the climb?

"At the surface" here means "in the first minute row that begins at 10 m or less". The placement cannot tell the surface from the last seconds of the climb ([second_review.txt](../../experiments/slow-click-surface-dive/second_review.txt), part 4).

- 197 of the 402 circles are drawn at 10 m or less. **87 of them are placed in the last climbing minute**, 89 in a first surface minute, 8 later, and 13 could not be placed. So nearly half of the slow clicks drawn at the surface do not count as marks here.
- The 82 slow clicks in the case minutes lie a median 11 s after the start of the row, at a table depth of 7.2 m or less ([after_review.txt](../../experiments/slow-click-surface-dive/after_review.txt)). This describes only those that fell on the surface side, and the depth follows from how the circles are placed. It is no independent check.
- If a surface circle within 60 s of the start of a surfacing also marks it, three cases are added (6, 6 and 7 minutes): 552 against 616.3, chance .094, 4 of 5 whales sooner, sign-flip .53. Still NOT HELD.
- **The cue is not separate from the slow click on the climb.** In 27 of the 46 cases the dive just ended has a slow click in a climbing minute by T-2258's limits, the cue of #3271. In 40 it has some slow click.
- No placed slow click of sw05_199a, 199b or 199c lies within 10 s of one on another of these tags ([after.txt](../../experiments/slow-click-surface-dive/after.txt)).

## Development, corrected

Before the score the 28 development tags gave 577 against 579.4 minutes (chance .36), and with time up alone 590 against 654.4 (.04) ([explore_surface.txt](../../experiments/slow-click-surface-dive/explore_surface.txt)). The plan expected NOT HELD from this. **These numbers count minutes in which no slow click could be seen.** 1,013 of the 6,189 surface minutes lie outside the drawn plots and were taken as unmarked. #3271 had described this gap on the morning of the same day. For the test whales the plan stops at the end of the drawn curve. Inside the drawings only (post hoc, [second_review.txt](../../experiments/slow-click-surface-dive/second_review.txt), part 5):

| Development tags, inside the drawings | Cases | Minutes seen | Expected | Chance | Whales sooner : later |
| --- | ---: | ---: | ---: | ---: | --- |
| The rule | 73 | 572 | 647.4 | .04 | 11 : 6 |
| Time up only | 77 | 590 | 725.9 | .01 | 13 : 4 |
| The rule, 2016 and 2017 | 59 | 460 | 447.1 | .62 | 6 : 4 |
| The rule, 2019 | 14 | 112 | 200.3 | .03 | 5 : 2 |
| The rule, no stay over 40 minutes | 73 | 572 | 565.4 | .35 | 11 : 6 |

This is no support for an effect either. One case of sw19_253c alone gives 1 minute against 86.0, without that whale the direction turns (−9.6), and by the planned conditions it is NOT HELD. But "development showed the same" (the earlier heading) was too strong.

The 2019 table also lacks many feeding marks ([T-2964](../../experiments/buzz-marks/README.md)). On development this touches only the row matched on the time since the last buzz.

A first version, slow clicks made deep (≥100 m) and not yet climbing, was dropped before scoring: a blind count found only 6 cases on 2 test whales ([blind.txt](../../experiments/slow-click-surface-dive/blind.txt)). Its development numbers (2,314 against 2,245 minutes, .97) have the same gap and were not computed again.

## Limits

- Five whales with cases, four dates, half of the cases from one whale (sw05_196a).
- These whales have now been used for at least three slow-click questions about the caller (T-2258, #3271 and this one), and sw05_199a, b and c also for [T01](slow-ascent.md) on another whale's depth.
- Slow-click times come from a drawing, at about one minute's resolution. Many circles overlap: the 402 drawn circles stand for 755 slow clicks in the thesis. A marked minute means at least one.
- The placement of the circles is the largest source of error. The second program shares it. T-2258's own second program and the maintainer's recount checked it.
- The minute table gives depth at the start of each minute. A surfacing that begins mid-minute may be counted from the next row.
- Development marks include nearby whales; test marks are the wearer's own by angle. The two parts are not measured alike. Open [#3338](https://github.com/DenisSergeevitch/whales2human/pull/3338) (@Waland2) looks at sw19_241a and b, two of the development tags (3 cases here), in another list of marks (S2648R): eight apparent replies came from four marks on one tag. Whether one slow click can be marked on both tags is open.
- Nothing here bears on listeners, meaning or cause.

## Corrected after review

Two reviews of 26 December 2026 changed these statements. The plan, the score and the verdict are as they were.

| Earlier text | Now |
| --- | --- |
| "Nobody has asked about the slow clicks made at the surface" (plan) | #3271 had tried it on the development tags. |
| "A parallel study of this contributor, not yet public" (`slow-click-rest`) | That is the branch of #3271. There is no separate study. |
| The result was aimed at the check *held* | The recordings were already listed as spent in #3274. |
| Without the stay of 105 minutes "428 against 572.7, chance .010, 4 of 5 whales, sign-flip .0625" | 428 against 530.8, chance .0475, 3 of 5 whales, sign-flip .19. |
| "36 of 46 surfacings shorter" as a lead for new whales (chance .014, then .096) | Withdrawn. It rests on a few long stays among the comparisons. |
| "Development showed the same" | 1,013 of 6,189 development minutes could not show a slow click. Inside the drawings 572 against 647.4, carried by one case. |
| Slow clicks at the surface against #3271's on the climb, as two different cues | In 27 of 46 cases both are there, and 87 of 197 circles drawn at the surface count as climb. |
| "389 circles stand for 755 slow clicks" | The 402 drawn circles do. 389 are placed. |

## Next

Nothing more on these tags. There is no lead from this page to follow. A public table, [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) (CC BY 4.0), has slow-click times to a fraction of a second, also for sw05_196a and sw05_199a, b and c. It could help to tell which of the circles were made at the surface and which on the climb. It does not say whose clicks they are, and [T-2648](../../experiments/click-imprint/attribution.md) found that on sw05_199a and b it cannot hold every click attributed to the wearer. We have not used it. A new test needs other males with slow clicks assigned to the wearer and a depth record, a score that a single long stay cannot carry, and its chance of passing worked out before the plan is fixed.
