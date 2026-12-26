# T-NEW · Can the pace of clicks tell when a coda will end? What held, what fell, what is open

@aklto with Claude Code (Claude Opus 5.5) · branch `guide/w01-ending-guide` · 26 December 2026 · Summary of 38 pages on [W01](../../discoveries/closing.md) and its rivals, plus [one new calculation](#new-calculation-does-the-gap-length-explain-the-matched-peer-advantage) planned before it was run · exploratory reanalysis of reused recordings

**In annotated tables, a long gap late in a rapid coda does tell that the row is about to end.** The first gap of 100 ms or more from click nine on leaves at most two more marked clicks in 154 of 162 Caribbean and 268 of 285 Pacific forecasts ([W01](../../discoveries/closing.md)). **What is not known is why.** Most Pacific forecasts are codas too short to miss. The 100 ms cut-off adds nothing stable over the gap's plain length. The advantage over similar calls rests on two Pacific field efforts. No study has yet shown that the whale stops rather than that annotators cut a row at a long gap.

**You can read this page instead of the 38 listed at the end.** A **coda** is a short pattern of clicks. A **gap** is the time from one click to the next. The **trigger** is W01's first gap of at least 100 ms ending at click nine or later. A **peer** is a call from the same date at the same click number, with elapsed time within 100 ms and opening pace within 10 ms, that has not slowed yet. **Within two** means at most two more marked clicks after the trigger.

## The numbers

| Comparison | Dominica development ([S01](../../SOURCES.md#s01-dominica-dialogues)) | Main Pacific ([S02](../../SOURCES.md#s02-pacific-codas)) | Source |
| --- | ---: | ---: | --- |
| All forecasts within two | 71/74 | 268/285 | [W01](../../discoveries/closing.md#what-happened) |
| Matched forecasts against peers | 52/54 vs 32.67 | 123/129 vs 105.17 | [W01](../../discoveries/closing.md#could-a-listener-just-count-clicks) |
| Each call counted once | 50/52 vs 31.83 | (one view per coda) | [second view](../../experiments/second-view/README.md) |
| Codas of 12 or more clicks only, peers too | 49/51 vs 30.00 | 18/22 vs 13.33, inconclusive | [T-184](../../discoveries/closing-ceiling.md) |
| No row used twice | +4 to +11 in 28 pairs | +6 to +10 in 71 pairs | [T-843](disjoint-peers.md), [closing-disjoint](../../discoveries/closing-disjoint.md) |
| 100 ms indicator added to a stopping model that sees the gap | (training split) | −0.050 and +0.026 bits per coda, both intervals include zero | [T-1177](../failed/w01-count-clock.md) |
| Advance warning, one or two clicks before the last mark | 49.45% vs 14.87% counting | 19.58% vs 21.01% counting | [#223](../failed/advance-warning.md) |
| Exactly one click left | 34 of 54 vs 7.83 | 38 of 129 vs 73.17 | [F03](../failed/one-click-left.md) |

The birth encounter ([S05](../../SOURCES.md#s05-birth-encounter)) adds 79/84 and 72/76 vs 42.17, one encounter, automatic annotation ([W01](../../discoveries/closing.md#what-happened)). The retagged Dominica table ([S19A](../../SOURCES.md#s19a-retagged-deployment)) gives 49/51 vs 31.1667 on the same encounters ([T-78](../../discoveries/closing-retagged.md)).

## What held

- **The forecast reproduces on the same recordings.** Another annotation of the Dominica tags gives 49/51 vs 31.1667 ([T-78](../../discoveries/closing-retagged.md)). With every row used once the forecast side still has more endings: +4 to +11 off Dominica ([T-843](disjoint-peers.md)) and +6 to +10 in the Pacific ([closing-disjoint](../../discoveries/closing-disjoint.md)). Moving one interior click by 1 ms on each date leaves 11.29 of 15.53 percentage points ([T-691](pivot-stress.md)). Counted against all its tests, W01 stands as worded on reused recordings ([T-1847](../../experiments/claims-multiplicity/README.md)).
- **It finds ends, not starts.** Read backwards, 55 long Pacific calls give 2 endings instead of 30 ([w01-both-ends](w01-both-ends.md)). But 24 of the 30 forward hits fall on the last click.
- **Long gaps sit at the end of rows, not anywhere.** Rotating the later gaps of each call gives 11.96 expected against 68 observed off Dominica ([closing-gap-order](../../discoveries/closing-gap-order.md)).
- **Where sound could be checked, no click was found after a forecast end.** In 16 stereo forecasts of 2 March 2015 the forecast is right in all 16, with the unmarked clicks or without them ([T-2698](ending-sound.md)). After 18 matched forecasts in WhAM clips, no peak passed the similarity rule, but the rule found known clicks in only 13 of 18, so no verdict ([#619](post-ending-audio.md)). Merging rows less than 600 ms apart keeps the Dominica gain at +18.33 from +19.33, again no verdict ([#107](moved-boundary.md)). The gap is not one unmarked click: removing 56 forecasts whose gaps fit a missed click left 104% of the advantage ([endings](endings.md#is-the-slowdown-a-click-nobody-marked)).

## What fell

- **"Exactly one click left."** It reverses in the Pacific: 38 of 129 against 73.17 ([F03](../failed/one-click-left.md)).
- **Extra warning before the last click.** Off Dominica 49.45% against 14.87% by counting, in the Pacific 19.58% against 21.01% ([#223](../failed/advance-warning.md)). A minimum of 41 targeted repairs of Pacific calls would close the difference, but no omission rate was measured ([w01-tail-omission](w01-tail-omission.md)).
- **"The 100 ms cut-off carries information of its own."** A stopping model that already sees the gap's length gained −0.050 and +0.026 bits per coda from it ([T-1177](../failed/w01-count-clock.md)); its sign flips with the ridge setting. On buzzes the share right rises smoothly with the limit, with nothing special at 100 ms ([T-2436](ending-without-listener.md)). On raw Hawaii audio the plain gap length beat the 100 ms cut-off ([T-1564](blind-audio-w01.md), post hoc).
- **"It beats peers in every clan."** It ties in Rapid-Increasing, 17/18 vs 17.00 ([T-46](../failed/clan-shared-ending.md)). Outside Galápagos 2013 and Ogasawara 2007–2008 the clans give 64/66 vs 64.00.
- **A listener reacting to the cue.** Another voice did not start sooner after a trigger ([T-463](../failed/w01-listener-start.md)), and the tag wearer did not either, with 17 scored triggers where 24 were needed ([T-2553](../failed/w01-focal-listener.md)). The pace does not return halfway after the trigger ([#1356](../failed/w01-immediate-return.md)), and a hidden tenth click adds 16.03 false alarms per 100 ([#786](../failed/w01-missed-tenth.md)).

## What contradicts what

1. **The matched peers against the stopping model.** W01 beats its peers by +17.83 in the Pacific. T-1177 finds that the 100 ms cut-off adds nothing beyond the gap's length. Its log row left the peer comparison untested. [The new calculation below](#new-calculation-does-the-gap-length-explain-the-matched-peer-advantage) scores the peers with that model. In the Pacific the model without the cut-off expects **more** advantage than observed (+27.50). Off Dominica it expects only 56% of it. The contradiction is between the two seas, not between the two methods.
2. **Short codas against long ones.** Every Pacific forecast in a coda of 11 clicks or fewer is a hit by arithmetic, 222/222. With codas and peers of 12 or more clicks only, Dominica keeps 49/51 vs 30.00 but the Pacific gives 18/22 vs 13.33, inconclusive ([T-184](../../discoveries/closing-ceiling.md)). Palindrome long codas tie their peers at 9/9 vs 9.00 ([T-193](../../discoveries/closing-clan-ceiling.md)). Catalogues capped at ten clicks cannot produce a miss at all ([T-93](../../discoveries/ending-2005-2012.md), [T-28](../../discoveries/fourth-click-new-encounters.md)).
3. **Two Dominica tables, one set of calls.** T-78 says the result reproduces. [T-3100](w01-coda-support.md) finds no matched forecast in either table that uses only calls of its own release: all 105 comparisons rest on shared or unresolved events. Both are right: it is a check of the annotation, not a second sample.
4. **Human tables against raw sound.** 268/285 (94.0%) in the tables, about 49–54% on raw Hawaii streams with their own detector, 0/15 on single-channel Caribbean audio ([T-1564](blind-audio-w01.md)). The rate in raw sound depends on how the detector cuts a train, so this neither refutes nor confirms W01.
5. **Order against a smooth cut.** Rotating the gaps loses almost every hit ([closing-gap-order](../../discoveries/closing-gap-order.md)), but a rule that cuts each call where successive gaps change least recovers all 68 hits and both misses ([T-926](../../discoveries/smooth-cut.md)). A rule like an annotator's, looking at the whole call, gives the same scores.

## New calculation: does the gap length explain the matched-peer advantage?

[Plan](../../experiments/w01-peer-model-plan.md) committed before scoring · [scorer](../../experiments/w01_peer_model.py) · [output](../../experiments/w01-peer-model-output.txt) · [separately written recount](../../experiments/w01_peer_model_check.py) · [its output](../../experiments/w01-peer-model-check-output.txt)

For each matched forecast and each of its peers I took the T-1177 models' probability of at most two more clicks at the trigger click, with the features and fitting of [`w01_count_hazard.py`](../../experiments/w01_count_hazard.py) unchanged. **R2** sees click number, opening pace, the previous gap, recent tempo and the elapsed time before and through the current click, so it sees the current gap without any threshold. **R1** is R2 without the current gap. **W** is R2 plus the 100 ms indicator. The model's expected excess is the forecast's probability minus the mean of its peers' probabilities, summed. Split B (primary) fits on the other Pacific years; A fits on Dominica; D fits on all Pacific and scores Dominica.

| Split | Matched | Observed excess | R1 expects | R2 expects | W expects | R2 share (95%, by year or date) | Observed − R2 (95%) |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| **B. Pacific, leave one year out** | 129 | +17.83 | +15.55 | +27.50 | +41.37 | 1.542 (1.002 to 6.286) | −9.66 (−24.33 to −0.09) |
| A. Dominica → Pacific | 129 | +17.83 | +18.34 | +26.07 | +50.17 | 1.462 (0.804 to 6.935) | −8.23 (−26.96 to +4.82) |
| D. Pacific → Dominica | 54 | +19.33 | +9.08 | +10.84 | +16.42 | 0.561 (0.386 to 0.959) | +8.49 (+0.09 to +18.64) |
| D′. as D, rows 2494 and 2496 removed | 52 | +18.17 | +8.90 | +10.49 | +15.84 | 0.577 (0.409 to 0.959) | +7.68 (+0.09 to +18.03) |

By the planned rules the verdict is **partial, undecided**. "Accounts for" needed a share of at least 0.75 and an interval of observed − R2 that includes zero. The share is 1.542, but the interval lies wholly below zero. The rules did not foresee a model that expects more than was observed. The recount reads the CSV itself and fits with SciPy. It gives the same counts, excesses, interval and verdict, except that it rounds the W residual to −23.54 instead of −23.53.

What it shows, without going beyond the planned numbers:

- **In the Pacific, the gap's length predicts all of the peer advantage and more.** A model with no 100 ms threshold expects the forecasts to beat their peers by +27.50, against +17.83 observed. The over-prediction is in the codas outside the two field efforts: there the observed excess is +1.67 against +16.01 expected. Galápagos 2013 gives +9.00 against +8.24, and Ogasawara 2007–2008 +7.17 against +3.24.
- **The peers are not balanced on what was known before the trigger gap.** R1, which never sees the current gap, already expects +15.55 of the +17.83. The plan named this as a control to check before reading R2, and it fails. Peers match on elapsed time through the trigger click. One possible reason, not computed here: a forecast reaches that time with a long last gap, so its run before was faster, and R1 can see that. Either way, "expected from peers" is not a counting baseline. It mixes the gap with other differences between the calls.
- **Off Dominica the advantage is larger than the Pacific-fitted model expects** ([output](../../experiments/w01-peer-model-output.txt), shares 0.561 and 0.849 rounded). R2 from the Pacific expects 56% of +19.33, and the interval of the remainder stays above zero on five dates. W expects 85%. This is a transfer between seas and annotation teams, so a different calibration could explain it as well as a different ending. 2015-03-02 supplies 36 of the 54 matched forecasts ([T-843](disjoint-peers.md)). Leaving one date out keeps the R2 share between 0.480 and 0.613.

**What this changes:** W01's matched-peer comparison and T-1177 do not contradict each other in the Pacific. The peer advantage there is the information in the gap's length, which T-1177 already had. The open difference is that Dominica forecasts end sooner than a Pacific-fitted gap model expects, as #223 found for advance warning. Off Dominica only five dates and one dominant day carry it.

## Recordings already spent on this question

Do not use these to test a rule that was chosen after reading this page.

| Source | What is spent |
| --- | --- |
| [S01](../../SOURCES.md#s01-dominica-dialogues) and [S19A](../../SOURCES.md#s19a-retagged-deployment) | The seven development dates (2014-04-16, 04-24, 04-29; 2015-03-02, 03-19, 03-26, 03-31). W01 was chosen on them. The later S01 dates are used by T-463 and T-240. |
| [S02](../../SOURCES.md#s02-pacific-codas) | All 56 dates with eligible codas, 1985–2014. Used by W01, T-46, T-184, T-193, T-691, T-1177, #1942, #1500, #1356, #786, #1299, #2656 and this page. |
| [S03](../../SOURCES.md#s03-galapagos-codas), [S04](../../SOURCES.md#s04-may-recordings), [S05](../../SOURCES.md#s05-birth-encounter) | All of them: 18, 12 and 96 eligible codas. |
| S07 WhAM clips, S08 Hawaii, S62R, Watkins tapes | 2015-03-02 clips, Hawaii 2017-07-19 and 07-31, both S62R rounds, the Watkins scoring tapes ([T-1564](blind-audio-w01.md), [T-2762](../../experiments/watkins-masters/README.md)). |
| `DominicaCodas.csv`, S28M, S28V, S782M | Capped at 10 or 12 clicks, so they cannot produce a miss. |

## The single test that would decide it

**Freeze R2 and W exactly as in T-1177, fitted on S01 and S02 together, and the W01 rule with its peers. Score them once on codas of 13 or more clicks from a collection outside S01–S05, annotated by people who do not know the rule, with continuous sound for at least one second after each marked end.** Stage 2 Pattern passes "settled" only if two things both hold. W must beat R2 in held-out log loss with an interval above zero by encounter. The marked ends must also hold in the sound: no click with the caller's pulse interval within one second after the end, in a detector shown to find planted clicks there. If W does not beat R2, the 100 ms cut-off is only a convenient threshold on gap length. If the sound continues, W01 forecasts the cut and not the whale. The open [#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250) (Gulf of Mexico raw sound) is the closest attempt in progress.

## Pages covered

Discoveries: [W01](../../discoveries/closing.md), [T-184](../../discoveries/closing-ceiling.md), [T-193](../../discoveries/closing-clan-ceiling.md), [closing-disjoint](../../discoveries/closing-disjoint.md), [closing-gap-order](../../discoveries/closing-gap-order.md), [T-78](../../discoveries/closing-retagged.md), [T-93](../../discoveries/ending-2005-2012.md), [T-201](../../discoveries/galapagos-cross-era.md), [T-926](../../discoveries/smooth-cut.md), [T-28](../../discoveries/fourth-click-new-encounters.md). Open: [T03](endings.md), [T-1564](blind-audio-w01.md), [closing-voice](closing-voice.md), [T-2698](ending-sound.md), [T-2436](ending-without-listener.md), [#107](moved-boundary.md), [#619](post-ending-audio.md), [#1299](w01-both-ends.md), [T-3100](w01-coda-support.md), [#1500](w01-prefix-rise.md), [#1942](w01-previous-template.md), [#1700](w01-tail-omission.md), [T-2952](watkins-crosspulse-ghosts.md), [T-843](disjoint-peers.md), [#7](may-boundaries.md), [T-691](pivot-stress.md), [rhythm template](w01-rhythm-template.md). Failed: [T-1177](../failed/w01-count-clock.md), [#223](../failed/advance-warning.md), [T-46](../failed/clan-shared-ending.md), [T-240](../failed/final-slowdown.md), [F03](../failed/one-click-left.md), [T-2553](../failed/w01-focal-listener.md), [#1356](../failed/w01-immediate-return.md), [T-463](../failed/w01-listener-start.md), [#786](../failed/w01-missed-tenth.md). Records: [T-1847](../../experiments/claims-multiplicity/README.md), [second view](../../experiments/second-view/README.md).

The counts quoted from other pages were taken from those pages. This page recomputed 123/129 vs 105.17, 52/54 vs 32.67 and 50/52 vs 31.83 from the source files (asserted in the scorer). The others were not recounted.

[Inputs and credit](../../SOURCES.md) · [Log](../../LOG.md) · [Participation rules](../../AGENTS.md)
