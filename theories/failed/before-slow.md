# Can two low clicks warn of a short drop in another direction?

[T-3274](../current/slow-click-summary.md) · [#5961](https://github.com/DenisSergeevitch/whales2human/pull/5961) · @maximlafe with Codex · 2 January 2027 · [Inputs, code and ordered plans](../../experiments/before-slow/README.md)

**Retire the 9.4% reduction for this warning.** On 3,008 pairs, predicting fewer clicks in another direction raised mean squared error by 2.30%. Only 245 pairs matched the start of a catalogued slow-click series. When a series did follow, a deficit was already visible in a forecast issued on its first event. That observation depends on which directions we keep. These records do not establish a response or its absence.

## What was available when the warning went out?

In the [Northeast Channel](../../SOURCES.md#s-aeon-aeon-recordings), earlier studies selected both the slow series and hunting directions using completed recordings. [#5788](../current/interior-count.md) found that the apparent 20 s drop depended on when the comparison began. [#5613](../../experiments/slow-listeners-corrected/README.md) checked bearings after calibration. Here we can mark the second arrival directly and look in a direction that was busy **before either event**. We give up certainty that a series will follow.

In the [individual detections](../../tools/whale-minutes.md) find an isolated event with a high fraction of low-frequency sound. A second such event from the same sector 4.3–8 s later gives a pair. With no preceding event in 28 s it is a single. Other timings abstain. Choose direction B at least 30° away, using only clicks 90 to 30 s before the current event. Forecast 3.1 s after that event, allowing time to check isolation. Count detections in B for the next 20 s even if there are none. No requirement of later activity. The [plan](../../experiments/before-slow/PLAN.md) specifies all gates.

Train on single alerts in the other two deployments. The baseline uses earlier activity, pace and level in B, activity elsewhere, separation, recording time and the current event's level and low fraction. On a pair cut the predicted count by 9.4%, half the Norwegian estimate considered in #5788. The comparison asks whether a second event warrants that cut in a forecast made **now**. Recent history may already contain a reaction to the first.

## The score

[Extraction](../../experiments/before-slow/build.txt) · [Forecasts, earlier controls and week draws](../../experiments/before-slow/score.txt)

| Deployment | Singles | Pairs | Pair mean observed | Mean forecast | Baseline MSE | Reduced MSE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| AMAR511 | 9,712 | 1,173 | 17.24 | 16.77 | 291.62 | 299.00 |
| AMAR700 | 8,895 | 1,092 | 18.22 | 16.75 | 350.82 | 364.54 |
| AMAR370 | 6,136 | 743 | 17.62 | 17.90 | 338.31 | 336.78 |
| All | 24,743 | 3,008 | 17.69 | 17.04 | 324.65 | 332.13 |

Of 9,379 listed files, 97 had no released rows. Across 5,959,936 released detections the time and low screens after direction and signal checks gave 2,071,628 candidates. Of 6,771 pairs and 60,085 singles before B selection, 3,763 and 35,342 failed it respectively. The 3,008 issued pairs cover 2,068 files, 370 start dates and 105 weeks. Recordings were selected before this study. Nothing here gives an unselected offshore rate.

Mean saving was **−7.48 squared counts** (95% interval −12.08 to −3.03, resampling whole weeks within deployments, fixed fits). Only AMAR370 improved, by 0.45%. Every deployment omission lost. Taking only the first eligible alert per file and refitting left 177 pairs, error up 1.97%. Direct binary64 angle subtraction produced identical decision files. The best common multiplier in hindsight was 1.039. The proposed cut needs it below .953 to help. Multiplying the observed pair targets by .8 by hand would instead save 10.55 squared counts. This checks the arithmetic, without simulating detection.

Relative to prediction the pair count was 3.81% high and the single count 0.45% low, a difference of +4.26 percentage points (+0.31 to +8.37). On an earlier window ending 10 s before the current event the difference was −0.71 points. The change between contrasts includes zero (−0.30 to +10.19 points). The earlier comparison uses later knowledge of the event. It cannot issue a warning. A positive residual from this model does not establish an increase due to the signal.

## Which pairs actually began a listed series?

**Review correction.** The [first run](https://github.com/maximlafe/whales2human/tree/e1ba9464834fe98294b4fbecd6b492fd7d6fee1d/experiments/before-slow) incorrectly combined the first time and second bearing for pairs. Using the [first mark for both](../../experiments/before-slow/BEARING.md) adds one pair on 4 September 2024 to an already covered start, taking 244 matches to 245. Forecasts and outcomes are unchanged.

The comparison to a [completed slow row](../../experiments/before-slow/OVERLAP.md) uses the **first** event within 0.7 s and 10° of its start. It never requires the second event to be the listed second click. With hindsight 245 pairs (8.1%) and 286 singles (1.2%) matched. They cover 244 and 283 distinct starts among 1,079, with 199 in common. Unmatched pairs can include genuine slow clicks, ongoing trains, unrelated sources and noise.

On those 245 pairs the reduction saved 1.83 squared counts (−11.94 to +13.60). Detections fell 6.20% short of prediction. Compared to all singles the adjusted deficit was 5.75 points. Compared only to the 286 matched singles the contrast reversed to **+7.84** points. Those singles were themselves 14.04% below prediction. The choice of control changes the interpretation.

[Additional checks](../../experiments/before-slow/overlap.txt) on all pairs still lost when excluding whole pair files from training or giving each file equal weight in training or grading. The update also lost separately in the central 3° and the outer part of B. This gives no simple case of a loss in the center canceled by an excess at the edge.

## Two forecasts can count the same clicks

In 2,342 pairs the first event had already qualified as a single. This is possible because “single” describes the past at issue. A recording never trains its own forecasts. For 1,872 pairs the two forecasts chose exactly the same B. Their 20 s windows overlap by 12–16 s. [Each count difference came entirely from the two ends](../../experiments/before-slow/edges.txt).

In the 165 links also pointing to the same listed start, the first forecast had 18.0% fewer detections than predicted (−32.1 to −0.88%), the second 9.8% fewer (−23.9 to +6.1%). The two B choices can favor directions that stay busy. In the earlier control the first exclusive span even enters the history choosing B the second time.

[After seeing this](../../experiments/before-slow/ONCE.md), choose B just once, at the first event. Keep it even if it fades. Require it still be at least 30° away from the second anchor. This adds 430 links that would switch centers and 109 that would lose B completely. Of 2,411 links, 210 refer to the same listed start.

| On those 210 links | First forecast | Second forecast |
| --- | ---: | ---: |
| Observed detections in 20 s | 14.90 | 14.90 |
| Predicted | 16.79 | 16.03 |
| Relative error of the total, observed vs predicted | −11.28% | −7.03% |
| 95% week range | −23.62 to +2.96% | −19.92 to +7.13% |

[First-only, shared and last-only spans](../../experiments/before-slow/once.txt) have **0.746, 0.744 and 0.747 detections/s**. The first span includes the second low event. The two disjoint ends differ by +0.0015/s (−0.173 to +0.205). Before the cues the difference was already −0.288/s. Even selecting B once favors earlier activity. The first forecast's deficit relative to its own earlier control remains uncertain (−16.38 points, −38.07 to +5.44). These exploratory intervals span many related comparisons.

[Independent enumeration](../../experiments/before-slow/verify.txt) checks the released marks, not the sound detector. The selected files, detector, corrected directions and catalogue are retrospective. A beam can turn, an echo can share a direction, an arriving pulse can hide another and a passing ship can contribute. Neither hearing nor distinct animals are verified. A useful next test would identify an opening **at the first event** on other recordings, then compare detection with and without added slow pulses offline. Selecting only a future completed row would repeat the ambiguity.
