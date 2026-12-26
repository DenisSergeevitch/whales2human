# T-new · A click hidden under the listener's own click is not a usable natural experiment in S19A

Stage 5 · Cause · exploratory · 26 December 2026, [corrected the same day](#corrected-after-review) · @aklto with Claude Code (Claude Opus 5.5, corrections with Claude Opus 5.6) · PR: not yet opened · [plan, committed before the score](../../experiments/cause-own-click-mask/plan.md) · [output](../../experiments/cause-own-click-mask/score.txt) · [replay and all later checks](../../experiments/cause-own-click-mask/README.md)

**This natural experiment does not work on the S19A tag table.** We wanted something that hides part of a call from one listener by accident. When another whale's coda overlaps the tag wearer's own coda, some of its clicks land within 20 ms of one of the wearer's own clicks. We assumed that the wearer cannot hear a click that arrives together with its own much louder one. Whether that happens depends on millisecond timing, so it could act like a coin toss.

On 673 overlaps from 14 dates it does not. The rule fixed in the plan passes Stage 5 `found` only if all four conditions hold. **Two fail: collided and clean overlaps are not alike (A2), and the wearer does not copy less after a collision.**

| Condition of the planned rule | Result | |
| --- | --- | --- |
| A1 · Collisions occur as often as the timing implies | 331 collided overlaps against 335.9 expected from shifting the other coda by 25 to 100 ms. Ratio 0.985 (0.863 to 1.171) | passes |
| A2 · Collided and clean overlaps are alike once the expected collision chance is equal, every p ≥ .01 | After a collision the other coda has 1.02 more clicks (p = .0002) and shares the wearer's type 12.7 points less often (p = .005) | **fails** |
| Effect · The wearer copies the other type less after a collision, interval wholly below zero and p ≤ .05 | 21 of 166 copies after a collision, 9 of 115 without. Stratified difference +4.9 points (−11.2 to +11.7), one-sided p = .88 | **fails** |
| Placebo · No difference in a type the wearer chose before any collision | −14.6 points (−26.8 to +9.7) | passes, the interval contains zero |

Intervals resample whole dates (95%). **The progress bar does not move.**

**The sample is also too small.** The plan scores this separately as F, and it is not part of the rule above. The wearer's next coda has the other coda's type in 10.7% of cases. Codas of other whales far away in time on the same tag would give 8.2%. That is an excess of 2.5 points (+0.9 to +6.1), and the smallest effect this sample could detect is 15.3 points. The planned verdict is "too weak". So the missing fall says nothing about hearing.

## What was already known

**A1 is a re-check.** [T-2538](../current/double-marks.md) ([#2538](https://github.com/DenisSergeevitch/whales2human/pull/2538)) had already compared the clicks of other whales with those of the wearer in this table, on the same 14 dates. Of its 2,353 codas of other whales, 337 have a click within 20 ms of one of the wearer's, against 331 when her clicks are moved by 60 to 400 ms. Within 1 ms it is 154 against 25. Two earlier studies saw the same marks. [T-319](../current/interference.md) found them first: in 282 overlapping pairs of five-click codas, 27 had inner clicks within 10 ms against 28.17 expected, and 20 of the 27 were closer than 0.1 ms. It is inconclusive about spacing. [T-2524](../current/second-voice.md) counted them in all 965 overlapping pairs.

**Copying had been tested too.** The [guide on coda choice](../current/coda-choice-summary.md) lists the studies. The nearest is [T-1443](wearer-heard-type.md), also on S19A. Knowing the type a wearer had just heard did not improve the forecast of its next type (−0.029 bits on 155 returns, −0.002 on 145 after faulty input was removed). A copy rate above about 22% is excluded if each return is a separate decision, and not if a whole tag shares one. A coda that began *after* the wearer's return matched it as often as the one heard before. Our 2.5 points have no such control, so they may be shared types and not copying.

**A whole call missing from a listener's tag is a different route, and it was tried.** The [T-2304 follow-up](../current/receiver-listing.md) ([#2519](https://github.com/DenisSergeevitch/whales2human/pull/2519)) asked whether a second whale moves differently before a call that its tag lists than before one it does not. It found no matched pair and is inconclusive. [T-1487](../current/deaf-surface.md) showed that whole exchanges are missing from the tables while a tag is at the surface, most likely because nobody annotated them. Our own open [#3272](https://github.com/DenisSergeevitch/whales2human/pull/3272) builds on these two. On four tag pairs, in the stretches where both tags list codas and both whales are at 5 m or deeper, all 160 calls of one wearer are listed on the other tag. So there is no missed group.

**This study differs in the instrument and the unit.** It hides single clicks and not a whole call, needs one tag and not two, and scores another whale's coda that overlaps the wearer's (20 tags, 14 dates). New here are the balance of collided and clean overlaps, the wearer's next type after each, and the size a detectable effect would need. The recordings are the same, so it adds no independent observations.

## A2 with whole dates resampled

The planned permutation treats the overlaps of one date as independent. They share wearer clicks and bouts, and 2 March 2015 alone holds 263 of the 673. After review we therefore resampled whole dates, for **both** gaps ([output](../../experiments/cause-own-click-mask/posthoc2.txt), [recount](../../experiments/cause-own-click-mask/check3.txt)). All of this was chosen after the score.

| Collided minus clean | Clicks in the other coda | Same type as the wearer, points |
| --- | ---: | ---: |
| Planned statistic | **+1.02 (+0.54 to +1.54)** | −12.7 (−23.9 to +2.5) |
| The same, separate recount | +1.02 (+0.57 to +1.51) | −12.7 (−22.6 to +1.5) |
| Dates joined when they share a wearer, 8 groups | +1.02 (+0.64 to +1.36) | −12.7 (−21.2 to +4.2) |
| 20 bands of collision chance, not 5 | +0.72 (+0.37 to +1.04) | −11.9 (−22.4 to +1.3) |
| Compared inside single dates | +0.80 (+0.38 to +1.66) | −10.5 (−18.2 to +6.3) |
| Regression on collision chance and date | +0.53 (−0.02 to +1.07) | −13.3 (−21.5 to −1.6) |
| Later dates only, planned statistic | +1.22 (+0.16 to +1.70) | −0.4 (−24.5 to +24.1) |
| Without 2 March 2015, planned statistic | +1.06 (+0.47 to +1.68) | −12.0 (−26.4 to +7.1) |

**The click-count gap survives.** Its interval excludes zero in every row but the regression, where it just includes it. The 135 overlaps of the later dates are too few for the stricter comparisons alone: inside single dates they give +0.53 (−0.16 to +1.43). **The type gap is borderline.** Its interval includes zero in every row but the regression. With 20 bands the click gap is smaller, so part of it comes from the coarse bands of the plan. We do not know what causes the rest, or the type gap.

**The planned p values have a flaw.** Labels are shuffled inside each date, but the statistic compares across dates, so the shuffled values do not centre on zero. Measured from their true centre the p values are .001 for the clicks and .007 for the type, and A2 still fails. Two consequences:

- On the later dates the type gap of −0.4 points sits against a centre of +10.6. Inside single dates it is −15.5 (−32.7 to +12.7), and p from the centre is .13. So the gap is not shown there, and it is not shown to be absent.
- The sixth covariate, later or earlier date, can never fail, because a shuffle inside a date does not change it (p = 1.0000). Collided overlaps come from later dates 12.3 points more often (−5.5 to +25.2).

## What A1 can and cannot say

A1 passes. The table still has a fault. Marks under 1 ms apart are 7.1 times as common as timing implies (192 against 26.9), and those 1 to 20 ms apart are too rare (358 against 511). Together they come to 550 against 538.

That is what we would see if two clicks a few milliseconds apart were often entered at one time. Such a pair is still within 20 ms, so the collision label stays right. T-2538 reached this reading because the doubled clicks fit the rhythm of both codas, and says the fault "looks mostly harmless". Neither study checked the sound.

Two variants in the output seemed to speak against A1. They cannot decide it. We made a table in which every collision label is right and only near pairs are merged, at the observed rates:

| Ratio of collisions to expectation | Real table | Made-up harmless table |
| --- | ---: | ---: |
| As planned | 0.985 (0.863 to 1.171) | 1.000 |
| Only marks 1 to 20 ms apart count | 0.709 (0.606 to 0.860) | 0.789 |
| The 152 overlaps with a mark under 1 ms dropped | 0.676 (0.579 to 0.854) | 0.794 |

Both variants fall well below 1 with nothing wrong in the labels. The real ratios are somewhat lower still, with intervals that include the made-up ones. The table alone cannot separate merged near misses from clicks given to the wrong whale.

## How much room is there for an effect?

The plan said a collision could take away at most the overall excess of 2.5 points. That was wrong, because 59% of the eligible overlaps are already collided. If a collision removed all copying, the whole excess would come from the clean 41%, and there it would be 6.2 points (14.9 at the upper end of the interval). Measured directly, the excess after clean overlaps is +1.6 points (−1.9 to +6.8), and after collided ones +3.1 (+0.3 to +7.5). All of these stay below 15.3, so F keeps its verdict.

Seeing a fall of 2.5 points at 80% power needs about 10,400 eligible overlaps, 37 times this sample. Over the interval of the excess that figure runs from about 1,800 to 87,000. For a fall of 6.2 points it is about 1,700.

**The outcome shows neither a fall nor a rise.** The interval reaches down to −11.2 points, so a fall of 6.2 fits it as well as no change. Inside single dates the difference is +4.2 points (−14.1 to +8.7), without 2 March 2015 −0.6, and on the later dates −11.8 (72 overlaps, −48.5 to +8.7). With a 30 ms window the planned figure is −1.2.

## Units, overlap and coverage

- A case is one non-wearer coda (`Focal` 0) that overlaps a wearer coda (`Focal` 1) in one recording. sw133b has no `Focal` and is left out (157 rows). Nothing was excluded as a duplicate or echo. The plan's 674 counted pairs of codas, and one other coda overlaps two wearer codas.
- **Shared events.** In 6 cases the same overlap is also a case on another tag of that day, and in 10 it is one with the roles swapped. With one tag per date (585 cases, 14 tags) every verdict is the same.
- **Disputed wearers.** 109 of the 1,423 wearer codas are credited to two wearers on one day, and [our rules](../../experiments/README.md#which-recordings-count) ask to exclude them. The planned score kept them. Without the 11 cases that use one, every verdict is the same.
- **Attachment.** By the [deployment table of T-1632](../../experiments/behaviour-labels/deployments.csv) 7 cases, all of 16 April 2014, reach into time when the tag was off the whale. Without them, and without them and the 11, every verdict is the same.
- **Dates.** The 7 dates before 2015-04-01 are development dates and the 7 from then on have been scored by earlier studies, including 2016-04-24 (2 cases), which the S01 file lacks. All are spent. On the development dates A2 fails. On the later ones it passes by the planned rule, with 135 overlaps and 72 eligible.
- **Missing answers.** In 38 of 319 eligible cases no wearer coda is listed within 10 s (22 after a collision, 16 without). They are left out and not counted as "no copy". The table is a partial annotation (T-1487), so this is not silence.
- **Windows.** With 10 ms A1 and A2 pass and the effect condition fails (+2.6 points, −11.3 to +12.5). With 30 ms A2 fails. `found` is not passed in any run.
- **The placebo is not separate evidence.** It is the type gap of A2 again, on the 348 cases in which the wearer started first.

## Limits

- **Masking is assumed.** We have no source and no measurement for how long a whale's own click hides an arriving one. The 20 ms are a guess.
- That a collision acts only through hearing cannot be tested here. Movement, depth and caller identity were not tested as rivals.
- A shift of 25 to 100 ms can move the other coda partly off the wearer's, so the expected chance is only roughly conditional on the overlap.
- With 14 dates, one of them holding 39% of the cases, resampled intervals are rough.
- It does not show that whales ignore overlapping clicks. It shows that this instrument cannot answer the question on this table.

## What would reopen it

Sound from two tags of one group, where a collision is measured on the waveform and not on listed marks. Then an outcome with a much larger association than type copying, or several thousand overlaps.

## Corrected after review

26 December 2026, before a pull request was opened. Two separate AI agents reviewed the branch against the data, one after the other. No planned number and no verdict changed. Earlier versions in this branch said the following, and it was wrong or not shown:

- *"The balance failure does not hold with whole dates resampled."* Only the type gap had been tested that way. The click-count gap survives.
- *"F alone rules out the test."* The planned rule does not contain F. It fails on A2 and on the effect.
- *"The type gap is absent on the later dates" and "sits mostly in the early dates."* See the flaw in the p values above.
- *"A1 passes only because two errors cancel."* The made-up table shows that a harmless fault gives a similar picture.
- *"The most a collision could take away is 2.5 points."* It is 6.2.
- *One tag per date still leaves a coda under two wearers.* It does not. The [recounts](../../experiments/cause-own-click-mask/README.md) differ at 10 ms by one overlap at the edge of two bands (chance 0.6, not 0.4).
- T-2538, T-319, T-1443, T-1487 and the T-2304 follow-up were missing or only named.
- Open [#3183](https://github.com/DenisSergeevitch/whales2human/pull/3183) was described as being about coda starts that nearly coincide. It is about codas of one date with nearly equal click gaps and has no bearing here.

The [plan](../../experiments/cause-own-click-mask/plan.md) stays as committed. It contains three of these errors: the ceiling on F, #3183, and 13 dates without sw133b (there are 14, since sw133a has the same date).

## Closest work

Beside the studies above: [T-451](../current/click-avoidance.md) asked whether the wearer moves its next click away from another whale's inside codas. It is inconclusive, and the fitted shift pointed toward the other click. [T-2655](near-collision.md) found no sign of a 30 ms dodge in hunting clicks. [T-15](count-copy.md) tested copying of the click count in the first half second. Open [#317](https://github.com/DenisSergeevitch/whales2human/pull/317) retired copying of the type just heard. Open [#3319](https://github.com/DenisSergeevitch/whales2human/pull/3319) reports that 56 of 441 overlapping pairs rank in the best tenth for filling each other's gaps, which bears on whether the phase is an accident.

Data: [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant (2026), field recordings by the Dominica Sperm Whale Project, retagged table SHA-256 `17b37605…`.
