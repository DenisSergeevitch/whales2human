# [NEW] · A slow click at the surface did not say that a male would soon dive again

**Not held.** Six male sperm whales tagged off Andenes, Norway, in 2005 and 2010 made slow clicks at the surface on 46 surfacings. The next dive came after 533 minutes in all, against 580 expected from the same whale's other surfacings matched on time up, length of the dive before and regular clicking. That is about one minute sooner per surfacing on average, chance .14. One stay of 105 minutes pulls this sum towards later (see below). Only 3 of 5 whales went sooner, and without sw05_196a the direction turns (303 against 256). The CALLER stage stays at level 1: the check *held* is not passed.

Owner [@aklto](https://github.com/aklto). Question, rules and programs by Claude Code (Opus 5.5). [Plan](../../experiments/slow-click-surface-dive/plan.md), committed in `6879ff233` before the single score.

## Question

Slow clicks are loud single clicks of male sperm whales, thought to be a call ([S378O](../../SOURCES.md#s378o-male-slow-clicks)). Oliveira et al. (2013) put 52% of them at the surface. Earlier work here asked only about slow clicks on the climb: [T-2212](slow-click-climb.md) (speed of the climb, failed), [T-2258](../../discoveries/slow-click-hunt-over.md) (hunting again in that dive; met its own threshold thinly, not passed by review) and open [#3271](https://github.com/DenisSergeevitch/whales2human/pull/3271) (hunting on the next dive, not held). Here: **after a slow click at the surface, does the caller start its next dive sooner?** The rival is time up and the length of the dive before, which may set both the call and the departure.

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

Each whale (cases, seen, expected): sw05_196a 23, 230, 324.3; sw05_199a 5, 35, 39.4; sw05_199b 5, 135, 76.6; sw10_147a 10, 109, 116.4; sw10_149a 3, 24, 23.4. sw05_199c has no marked surface minute. Expected minus seen without any one whale: at least −47.3. Whale-level sign-flip chance .56. **NOT HELD.**

A [second program](../../experiments/slow-click-surface-dive/recount.py), written from the plan text with its own reading of the minute table, gives the same cases, minutes and verdict ([recount.txt](../../experiments/slow-click-surface-dive/recount.txt); chance .13 with another random stream). It shares with the main program only T-2258's reading of the figure.

## What the test really asked (found after the score)

From [after.txt](../../experiments/slow-click-surface-dive/after.txt), post hoc:

- **All 46 cases are the first minute at the surface.** 46 of the 51 marked surface minutes are the first minute of their surfacing. These slow clicks fall in the first surface minute, not later in the stay. So the test asked whether a surfacing that **begins** with a slow click is shorter than other surfacings after a dive of similar length. That is close to the question of a parallel study of this contributor (claim `slow-click-rest`: slow click on the climb against the whole surface stay, same six whales), not yet public.
- **Counted by surfacing, most went sooner.** 36 of 46 surfacings ended sooner than expected, 10 later (sw05_196a 22 of 23, 199a 3 of 5, 199b 4 of 5, 147a 6 of 10, 149a 1 of 3). A score of +1 for sooner and −1 for later gives chance .014 with the same rotation (.096 with the fairer null added after review, below), but the whale-level sign-flip chance is .125 (4 whales to 1). In ln minutes the effect is small (104 against 106.4, chance .10). One stay of 105 minutes on sw05_199b (expected 7.3) outweighs most of the rest in the planned minute sum. All of this was chosen after seeing the cases and decides nothing.
- **Same-day tags do not share marks.** No placed slow click of 199a, 199b or 199c lies within 10 s of one of another of these tags (0 in all three pairs).

## After review (post hoc, 26 December 2026)

A reviewer agent that saw only the branch raised five points that we could check. None changes the verdict. From [after_review.txt](../../experiments/slow-click-surface-dive/after_review.txt):

- **A fairer null for the lead.** The planned roll also moves marks to late surface minutes, but every case is a first minute. We rolled the marks only among each whale's first surface minutes. Planned minutes: chance .24 instead of .14. Count by surfacing (36 of 46): chance **.096** instead of .014. The lead is weaker than the first post hoc number suggested.
- **Surface or end of the climb?** The 46 case minutes hold 82 placed slow clicks, median 11 s after the start of the row and 53 of them in its first 20 s. The table depth at the placed second is 0 m in the median and at most 7.2 m, none deeper than 10 m. That depth is not an independent check: the placement picks the second whose table depth fits the drawn circle. The circles were drawn at the surface. A slow click made in the last metres of the climb cannot be excluded at this resolution. "At the surface" here means "in the first minute that begins at 10 m or less".
- **The one long stay.** Without the 105-minute stay of sw05_199b: 428 against 572.7 minutes, chance .010, 4 of 5 whales sooner, sign-flip .0625. That would still be NOT HELD by the planned rule. Removing a case after the score is not allowed by the plan, so this decides nothing. It does show that the planned minute sum was driven by that one stay.
- **Recount scope.** The second program now also gives the numbers without sw05_196a (303 against 255.7) and the count by surfacing (36 against 10). It still shares T-2258's placement of the circles with the main program. The placement is the largest source of error and is not checked again here. T-2258's second program and the maintainer's recount checked it.
- **Shared pool.** Cases of one whale draw their expected values from the same other surfacings, now said above.

## Development showed the same

On the 28 development tags ([explore_surface.txt](../../experiments/slow-click-surface-dive/explore_surface.txt)) the rule gave 577 against 579.4 minutes (chance .36); with time up alone 590 against 654.4 (.04). The plan said beforehand that it expected NOT HELD. A first version of the question, slow clicks made deep (≥100 m) and not yet climbing, was dropped before scoring: a blind count found only 6 cases on 2 test whales ([blind.txt](../../experiments/slow-click-surface-dive/blind.txt)), and on development it showed nothing (2,314 against 2,245 minutes, .97).

## Limits

- Five whales with cases, four dates, half of the cases from one whale (sw05_196a). The whale-level condition needed all five to go the same way.
- Slow-click times come from a drawing, at about one minute's resolution; many circles overlap, so 389 circles stand for 755 slow clicks in the thesis. A marked minute means at least one.
- The minute table gives depth at the start of each minute. A surfacing that begins mid-minute may be counted from the next row.
- Development marks include nearby whales; test marks are the wearer's own by angle. The two parts are not measured alike.
- The figure's reading, the clock shift and the surface minutes are shared with T-2258 and #3271. These six whales have now been used for four slow-click questions.
- Nothing here bears on listeners, meaning or cause.

## Next

The case-count lead (36 of 46 surfacings shorter) and the fact that the usable surface slow clicks come on arrival suggest one specific test for new males with tags: **does a surfacing that begins with the wearer's own slow click end sooner than the same whale's other surfacings after a dive of similar length, counted by surfacing sign with each whale weighted once?** It needs other whales than these six, with slow clicks assigned to the wearer (by angle at the tag) and a depth record.
