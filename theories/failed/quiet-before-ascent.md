# Could a 30-second gap warn of another whale's ascent?

T-5012 · [#5012](https://github.com/DenisSergeevitch/whales2human/pull/5012) · 29 December 2026 · @astandrik with OpenAI Codex · Exploratory
[Movement guide](../current/listener-summary.md) · [Plan and chronology](../../experiments/quiet-before-ascent/plan.md) · [Numbers and replay](../../experiments/quiet-before-ascent/README.md)

**A 30-second gap in the other tag's click list could precede at most 17/55 eligible final climbs.** Two of those 17 overlap dives missing from the list on `119b`. Excluding the affected starts leaves **15/53**. None of the 17 shows marks resuming within the same continuous deep spell. Even this upper count gives the forecaster the answers, unlimited abstentions and a choice of clock correction for each climb. With the original fixed rule, four of fourteen warnings preceded a short rise. None anticipated a final climb in the thirteen cases with an observable final climb.

A gap in a list may reflect the detector. The useful next check needs **210 selected marks** on the original recordings. If independent readers confirm any 203 of them as clicks of the intended animal within one second of the listed time, at most 27 of the 55 climbs could have a warning. The same limit holds if confirmation is lost for any one date and all remaining marks are sound. These are separate scenarios. No one has made those audio judgements here.

## Start from the animal that moves

A and B are different recorders on the same date. Pressure on B defines the outcome. To count a local rise, we slide a ten-second window in one-second steps over a minute. B must gain at least five metres in each window. We take the first qualifying start after a failed one. A final climb sustains that pace until B crosses into water shallower than 100 m. We do not observe breathing from this threshold.

In the seven pairs used by [#4312](ascent-order.md), 83 completed spells had a qualifying final climb. For 55 we found a possible decision history on both tags 23–610 seconds earlier. At that point each had spent five minutes at depths of at least 100 m and was at least 200 m deep. B passed a prior-motion screen. The [fixed coverage mask](../../experiments/quiet-before-ascent/plan.md) also requires enough pressure data to check the outcome. This selection uses no subsequent gap or last click. It is a retrospective set of opportunities.

We now ask what *could* work. Require 10–120 s between the issued warning and the start on B. Allow 0–30 s to recognize and report a gap and ±5 s relative clock error. These are sensitivity settings. On nominal clocks the gap may end anywhere **5–155 s before B starts**. Search this whole interval. Allow repeated alerts, any preceding rhythm and any tag depth at the actual warning. Even a perfect selector needs at least one uninterrupted 30 s without a listed mark on A.

| Dominica date | Local rises permitting a gap | Final climbs permitting a gap | Local hits / alerts with fixed rule |
|---|---:|---:|---:|
| 16 Apr 2014 | 5/21 | 2/4 | No alerts |
| 24 Apr 2014 | 13/32 | 1/8 | 1/4 |
| 29 Apr 2014 | 26/60 | 7/12 | 1/3 |
| 2 Mar 2015 | 3/36 | 1/10 | 1/2 |
| 19 Mar 2015 | 2/9 | 0/5 | 0/3 |
| 31 Mar 2015 | 9/61 | 4/12 | 1/1 |
| 10 Apr 2015 | 3/10 | 2/4 | 0/1 |
| **All** | **61/229** | **17/55** | **4/14** |

The 55 are included in the 229. The last column starts from alerts, so its denominator differs. Many rises belong to the same dive. Some animals recur. Removing one date at a time gives 10/43 to 16/45 for final climbs. On 29 April alone 7/12 fit. At least one prior movement flag on A fits before 50/55 final climbs and before 189/229 local rises. Motion and gaps can coincide. These counts describe opportunities, without testing which animal heard a sound.

## Did the marks resume in the same dive?

[@YevgeniyMovsesov’s recount](https://github.com/DenisSergeevitch/whales2human/pull/5012#pullrequestreview-6549949304) reproduced the original counts and asked whether these gaps were pauses within a hunt. The reviewer used Claude Code to implement the written method with the results visible. We checked the suggestion on the same files. We can observe depth and marks here. Whether a whale was hunting or making the recorded clicks remains uncertain.

**Missing dives.** A known [gap in the click list](../../experiments/click-gaps/README.md#what-the-missing-dives-do-to-merged-results) affects two dives of `sw14_119b` on 29 April. Each overlaps the search region of one final climb and five local rises on the other recorder. All of those starts already allowed a 30 s gap. Treat their acoustic status as unknown. Excluding just those windows leaves **15/53 final climbs** and **51/219 local rises**. We kept the reverse direction and the other dives. No clicks were invented.

**Returns at depth.** Look for two consecutive marks on A that allow a warning before B starts. For the stricter count require every pressure second between the marks to show a depth of at least 100 m. A start counts once even if several intervals qualify. The [recount](../../experiments/quiet-before-ascent/evidence/interruptions.json) uses the original 55 starts.

| Gap required | Any gap | Marks on both sides | Next mark at ≥100 m | Same continuous deep spell |
|---|---:|---:|---:|---:|
| 30 s | 17/55 | 15/55 | 14/55 | **0/55** |
| 10 s | 35/55 | 33/55 | 32/55 | **17/55** |

All 15 complete intervals in the first row include a measured depth shallower than 100 m. The shortest lasted **875.35 s**. Another two run to the end of usable observation with no next mark. Both reached shallower water before that boundary. Even where some pressure data were missing, the evidence of shallower water comes from an observed bin. A next mark at depth alone would have missed this distinction in 14 cases. Changing just the continuity threshold to 80 or 120 m leaves the last column unchanged. The next mark is available only in hindsight.

**For comparison**, weight the fraction of eligible deep seconds on B that allow a 30 s gap by the number of final starts in each direction. This gives **15.37 per 55** versus the observed 17. Removing the affected windows from both seconds and starts gives **13.50 per 53** versus 15. Nearby seconds overlap and dive phase can differ. This comparison gives no test of significance. The [rules](../../experiments/quiet-before-ascent/method.md#missing-dives-and-returns-at-depth) were added after review. The original alert and forecast scores below stay on their original samples.

## Where the limit breaks

* A 10 s gap can fit 35/55. Merging local starts less than 120 s apart gives 57/213 for the 30 s rule. Counting the first eligible start in each deep spell gives 17/67. Using ten metres per twenty seconds gives 17/55 final climbs.
* Allow a delay up to a minute and ±30 s on the clocks. The ceiling rises to 18/55. For **all 83** completed climbs, 16 lack full coverage on A. Credit all 16 as possible successes. The usual settings allow at most 25 + 16 = 41, the wider ones 26 + 16 = 42. Dropping 2 March also lets the upper count pass half, at 38/70. We draw no stable below-half conclusion for all 83.
* A different rule might need no gap. Our result leaves open short interruptions, information in the clicks themselves, rare responses and errors in the timing or attribution of marks. It says nothing about intent.

## Which errors could overturn it?

Adding missed clicks to fixed windows can only close gaps. Extra detections, echoes or clicks from another animal can hide a real gap. Give an auditor perfect knowledge of which listed marks to ignore. Charge a disputed mark only once, even if it matters to two rises.

| Fixed panel | Half requires | Fewest removals to reach half | Fewest trusted marks to rule out half at exact times |
|---|---:|---:|---:|
| Final climbs | 28 | **296** | 168 |
| Local rises | 115 | **1,204** | 639 |

For the 55, successive targets on one timeline are at least 2,950 s apart. Each has a 180 s region to check. The 11 least expensive new opportunities cost 21, 22, 22, 23, 28, 28, 29, 30, 31, 31 and 31 marks. They sum to 296. For the local rises, separate prices would sum to 1,469 because regions overlap. Two different [interval calculations](../../experiments/quiet-before-ascent/method.md) agree on 1,204. With 1,203 optimally placed exclusions we can reach only 114. These are sharp costs for the relaxed question. They are not estimates of error prevalence.

**After excluding the affected starts**, half of 53 requires **27**, at a cost of **329** removals. Reaching the original count of **28** on the reduced list costs **362**. For the local rises, reaching 110 of 219 costs **1,344**. Summing individual prices would give 1,634 and charge shared marks more than once. [All 274 prices](../../experiments/quiet-before-ascent/method.md#checking-the-reduced-lists) agree with a second calculation using the original curves.

## A test small enough to review by ear

A confirmed direct click at time x with uncertainty ±1 s rules out 30 s without a click for every cutoff from x + 1 inclusive to x + 29 exclusive. Six such intervals can cover all 150 seconds. We found six suitable marks in each of 35 disjoint time intervals preceding final climbs. Seven failed checks can spoil at most seven groups, leaving at least 28 climbs ruled out. Eight can break the guarantee. The [blinded protocol](../../experiments/quiet-before-ascent/review.md) generates the lists locally. The protocol withholds B’s outcomes from both readers. Common misidentification remains possible even when they agree.

## If one date cannot be checked

The [first list](https://github.com/astandrik/whales2human/blob/d600ffe4e09d75c068170ad20604d845a826498a/experiments/quiet-before-ascent/evidence/intervals.jsonl) placed nine of the 35 groups on 2 March. If all confirmations from that date were missing, it would exclude only 26 climbs. **[@vivogf](https://github.com/DenisSergeevitch/whales2human/pull/5012#issuecomment-8190840710) proposed moving two groups to 16 April.** We made that change before any listening. The new list shares 198 of its 210 marks with the first list.

With all 55 pressure starts retained, losing the confirmations on any single date now leaves **at least 28 excluded**, allowing at most 27 warnings. The [seven date counts](../../experiments/quiet-before-ascent/evidence/date-loss.csv) use both recorders together. On 2 March the possible count falls from 29 to 27. This is a check on missing confirmations. Dropping the pressure starts of an entire date would ask a different question.

The [minimum is still 210](../../experiments/quiet-before-ascent/method.md#one-missing-date). The two safeguards apply separately. Losing seven groups on one date **and** an essential mark in another group can leave only 27 excluded. These are calculated limits. The readers have not yet judged the clicks.

For a project that must tolerate **both** losses, @YevgeniyMovsesov proposed [223 marks on 37 climbs](../../experiments/quiet-before-ascent/method.md#one-date-and-one-more-rejection). The largest date has eight groups, leaving 37 − 8 − 1 = 28 after an extra rejection elsewhere. We verified this budget for one cover per climb. The proposed 210-mark list and the 742-mark local list remain unchanged.

## Did a fixed warning help?

After eight regular marks on A we waited 30 s, canceling the alert if another mark arrived by then. We allowed 10 s to process it. At the last mark, B had to pass the pressure screen. A already showed signs of rising at 13 of 14 last marks. B showed such signs at four actual issue times. The four local hits leave ten false alarms. Shifting the alerts 120 s earlier gives one hit, 120 s later three, holding the same opportunities fixed.

Even allowing hindsight to choose **one common wait anywhere from 3 to 480 seconds**, the **fraction of correct alerts cannot exceed 5/11**. This rule issues every qualifying alert. It uses one relative clock shift per date, within ±5 s, with eligibility recomputed. The [twelve intervals](../../experiments/quiet-before-ascent/evidence/bands.csv) cover every real wait. [A 200 s example](../../experiments/quiet-before-ascent/evidence/attained.csv) attains the bound. If B must still pass the screen when the warning is issued, a selected wait leaves just **one correct alert out of one**. The precision bound ends there. The opportunity bound above already allows unlimited abstentions.

The original forecast test used **eight dates and 17 tags**. It included a third tag on 19 March and the 1 April extension. Predict a new local rise every ten seconds, compare one withheld block at a time and weight the seven blocks equally. Of 6,494 directed rows, 39 lack a complete outcome. The 6,455 scored rows contain 6,139 distinct B times. Multiple A views share the weight.

| Information at prediction | Brier loss, lower is better |
|---|---:|
| B's movement and recent marks | 0.163065 |
| Add movement on A | **0.161764** |
| Also add 0.10 probability during a qualifying pause | 0.162802 |
| Use A's pause status from two minutes earlier instead | 0.162385 |

The small gain over B alone disappears against shared motion. Loss worsens by 0.001038. The sign holds after dropping each block at fixed predictions, on grouping repeated wearers and at both clock perturbations. Of 371 scored signal rows, 116 were positive. These represent only 19 distinct first future starts. Every one already had an upward motion flag on A at its last mark. Only two qualifying breaks on the scored grid lacked that flag.

At fixed shared predictions, even a different upward adjustment on every scored signal row could save at most 0.004363, below the planned 0.005. Giving every missing signal outcome to the hypothesis raises this to 0.005284. Requiring the added amount before clipping to be nondecreasing within each pause gives an [upper bound](../../experiments/quiet-before-ascent/method.md) below 0.004071 even with those favorable outcomes. A different baseline or a change of either sign is a different forecast.

## How this extends the earlier work

| Prior study | What it established | What changes here |
|---|---|---|
| [#1635](https://github.com/DenisSergeevitch/whales2human/pull/1635) by @vezmenov and [#3699](pause-follow-through.md) by @ormeilu | Two 20 m rises in ten cues among 1,287 forecasts, one continuing for three minutes | Four shared dates. We count the new pressure starts that had **no** usable warning, including those where B kept clicking. |
| [#2482](../current/pause-or-rise.md) by @Shalimov04 | All 73 first disagreements were climbs with clicks | We can bound coverage without finding a matched example of a pause at depth alone. |
| [#3357](../current/gaps-before-climb.md) by @EugenDeSavoyen | Gap order changed depth error from 65.88 to 65.23 m on 225 forecasts. A continuing descent mattered. | Same eight dates for the grid, a new onset endpoint and explicit costs of errors in the click list. |
| [#4301](../../experiments/between-climbs/README.md) by @ormeilu | B was already climbing in both 2 March cases before A's last usual mark | Apply a sustained ascent criterion to both directions on all seven pairs. Count every false alert. |
| [#4312](ascent-order.md) by @ormeilu | Motion predicted 17 of 18 orders of return to the top ten metres after both were rising | Same pairs. This warning must arrive **before the start** of B's ascent. |
| [#4945](https://github.com/DenisSergeevitch/whales2human/pull/4945) by @SeiOkami | Bottom exits within 180 s occurred in 3/8 exposed and 4/8 age-matched windows, all on 2 March | A separate question about shared dive phase. We measure how often the acoustic condition could fit before a pressure transition, allowing A's motion as a competing forecast. |

The contribution is a ceiling for a whole family of advance warnings, with a measurable price for overturning it and an alternative way to certify it by positive clicks. We retire the high-coverage 30 s rule on this panel. For a new test, confirm the emitters and arrival times on unseen pairs, fix a shorter pause and a false-alarm budget in advance, then compare with the same motion histories.

[Marques and the field and annotation teams, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) supplied the listed times. [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture) supplied pressure. The [wear estimates](../../SOURCES.md#s1821w-wear-estimates) and [pressure masks](../../experiments/pressure-faults/README.md) limit when we can use them. The analysis and two computational implementations were prepared by Codex. OpenResearch contributed checks of abstract interval questions. No new encounters or independent human validation are claimed.
