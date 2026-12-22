# T-1168 · When one train changes, does another follow?

@AlexVolkov31 with OpenAI Codex · [#1168](https://github.com/DenisSergeevitch/whales2human/pull/1168) · [Frozen plan](https://github.com/AlexVolkov31/whales2human/blob/b22e3a0ddc675ea1a38863ffb6940aaff2554717/experiments/reply-profile-plan.md) · [Replay and checks](../../experiments/README.md#t-1168) · [Diagnostics after the scores](../../experiments/reply-profile-audit.md)

**None of ten forecasts cleared the comparison.** Suppose one source adds two clicks. Predict one more click from a second source than on its own last train. This helped on 3 of 58 targets, hurt on 16 and tied on 39. The two apparent spectral gains reversed on removing a block with just two linked examples. Retire this fixed tracking rule here. Other ways of responding remain open.

### Why this test

[#1056](https://github.com/DenisSergeevitch/whales2human/pull/1056) and [#1068](https://github.com/DenisSergeevitch/whales2human/pull/1068) studied when a second pulse class starts. [#1111](https://github.com/DenisSergeevitch/whales2human/pull/1111) asked about coda context on tags. Here we ask whether the **change** between two earlier calls of one class forecasts how the next train of another class will sound. Stable differences in body size, repertoire or recording level could otherwise make absolute values misleading. [#1049](https://github.com/DenisSergeevitch/whales2human/pull/1049) motivated the no-reuse check.

### One target, four competing forecasts

Use one recording clock. Estimate provisional classes from the spacing of pulses **inside** clicks, independently of the timing between trains. At 100 ms after the last marked click of A, use the latest earlier reliable train B with pulse spacing at least 0.20 ms away. A0 and B0 are earlier trains within 0.05 ms of A and B, respectively. The [plan](../../experiments/reply-profile-plan.md) fixes the 60 s history, filtering, ten measurements and decision rules. The first reliable B-band start after B ended must fall in the 15 s after decision. The design conditions on finding such a mark. Some intervening unknown calls or calls of other classes may go by.

For each measure, take B as the starting point. **Signal** adds half of A − A0. **Hold** keeps B. **Own** adds half of B − B0. **Reverse** subtracts that half. **Back** tests the same signal on a change completed before A began, predicting B from B0. No fitting. Counts can be fractional predictions. Each method scores exactly the same targets.

### Results on remote audio

Mean absolute errors count each contributing recording block equally. Win/loss/tie counts are raw target comparisons of signal with hold. Gain is the percent reduction relative to hold, so a negative number is worse. Back compares with holding B0. The last column gives the full range of forward gains after deleting one block, an influence check with four blocks.

| Prediction | W/L/T | Signal | Hold | Own | Reverse | Gain % | Back % | Omit one % |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1. Click count | 3/16/39 | 0.330 | 0.256 | 0.360 | 0.289 | -28.86 | -24.21 | -42.79 to -13.64 |
| 2. Log span | 17/39/2 | 0.346 | 0.277 | 0.343 | 0.254 | -25.11 | -41.10 | -37.42 to -21.09 |
| 3. Log median gap | 21/37/0 | 0.518 | 0.426 | 0.508 | 0.411 | -21.46 | -31.66 | -29.05 to -14.44 |
| 4. Closing / opening¹ | 17/41/0 | 0.449 | 0.375 | 0.442 | 0.346 | -19.96 | -2.11 | -26.70 to -15.79 |
| 5. Pause position | 4/19/35 | 0.145 | 0.068 | 0.120 | 0.089 | -112.23 | -68.03 | -223.33 to -51.75 |
| 6. Unevenness¹ | 20/38/0 | 0.267 | 0.209 | 0.233 | 0.201 | -27.82 | -100.38 | -30.53 to -20.75 |
| 7. Level (dB) | 25/33/0 | 8.092 | 7.381 | 8.046 | 7.249 | -9.64 | 4.72 | -12.56 to -5.27 |
| 8. Level rise (dB) | 22/36/0 | 3.726 | 2.650 | 3.385 | 2.345 | -40.60 | -9.87 | -49.74 to -27.23 |
| 9. Centroid (kHz) | 25/33/0 | 1.805 | 1.889 | 2.223 | 1.755 | 4.44 | -26.90 | -13.22 to 7.10 |
| 10. Bandwidth (kHz) | 25/33/0 | 0.775 | 0.887 | 1.064 | 0.898 | 12.69 | -46.52 | -41.31 to 24.93 |

¹ Closing uses the log ratio of last to first gap. Unevenness is the standard deviation of log gaps. Pause position runs from zero to one. All logs are natural.

**1–8 failed against holding B.** Each remained worse on every single block deletion. **9–10 are inconclusive.** Centroid fell short of 10% and lost to reversing B's own change. Bandwidth beat all three rivals by 12.69%, 27.20% and 13.75%, respectively. Its gain fell to −41.31% without CETI23-037, which contributed only worksheet rows 16 and 2 as targets. Both used row 17 in their histories. In CETI23-223 the prediction from row 178 to target 177 missed on width even in the stricter timing and no-reuse subsets. In CETI23-225, row 23 to 22 helped on width and hurt on centroid.

| Check | Targets | Centroid gain % | Width gain % |
| --- | ---: | ---: | ---: |
| No unknown or third band intervening, start >0.5 s after A ends | 17 | −13.65 | −41.64 |
| Greedy sets of five calls with no row reused | 28 | +2.16 | −13.56 |
| Conservative history, order and horizon screen, ±50 ms per endpoint | 47 | −11.10 | −36.87 |
| Collapse all 2023 into one group alongside 2022 | 58 | −6.91 | −16.66 |

**Could the 50% step simply be too large?** A [post hoc check](../../experiments/reply-profile-audit.md) lets the step be any fixed positive fraction. The block-weighted absolute error is convex in that weight. Its right slope at zero is positive for measures 1–5 and 8, even after deleting any single block. Thus **no positive fixed multiplier** of A's change can improve on zero for these six measures on this sample, with this loss and weighting. This does not cover nonlinear rules, specific partners or other samples. For 6, 7, 9 and 10 the full-sample slope is negative. No alternative weight was selected.

### What the sample permits

- [S62R](../../SOURCES.md#s62r-remote-codas), Project CETI and the University of Haifa team. All 33 clips and companion sheets, 1,184 rows. Of these, 2 had fewer than four clicks and 305 failed the pulse gate. Of 877 usable cues, 86 lacked headroom. Further exclusions in order were 116 without B, 166 without A0 and 197 without B0.
- Of 312 forecasts, 165 had no qualifying marked return in time, 61 already had a B-band start before or at decision and 28 reused a target. Keep the earliest forecast per target. **58 distinct target rows in nine files**. These rows can share other history and other targets can reuse them as history. The code checks decisions against truncating history and replacing all subsequent marks. No inference about silence.
- [S120](../../SOURCES.md#s120-dominica-pulse-intervals) provided dates by filename only. [Date table](../../experiments/reply-profile-plan.md#scope-and-prior-information). Four of 14 conservative blocks contributed. CETI22-027 gave 11, CETI23-037 gave 2, the 104 block gave 3 from 109, and the 203 block gave 42 from 203/203b/222/223/224/225. The March 13 link joins 205 and 221. Dates remain unresolved for 39 targets. No independent test set. The cross-file check found six near matches in 273,348 equal-count pairs. Absolute waveform correlations peaked at 0.14–0.40 against 0.02–0.05 displaced. None cleared 0.9. Further overlapping views are possible.
- All clips use 96 kHz PCM. CETI22-027 uses the channel mean, the rest mono. No scored click window hit the digital clipping screen. Gain, range, head direction, background, channel response, pulse estimates and echoes can affect these measurements. No synchronized second source check proves two animals. A reliable return may skip a real reply with an uncertain pulse. We assume the worksheet boundaries, with no online end detector. Arrival at a whale, a deliberate answer and the meaning of a signal remain unknown. See [#1081](https://github.com/DenisSergeevitch/whales2human/pull/1081) on selection by pulse interval.

**Next test.** On new dated exchanges with independent source assignment, score the same directional rule against own history on disjoint rows. For spectral claims, first require agreement across synchronized receivers or calibrated channels and report the smallest group's influence.
