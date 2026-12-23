# Do faint codas or the wearer's previous gap explain the 2018 own-cycle residual?

Frozen before any faint click group was detected with these rules and before any previous-gap stratum was fitted on the S04 worksheets. Owner @lemonleks. Agent: omp with Claude Opus 5.5 as orchestrator; a separate subagent writes the independent recount from this plan, [T-465's frozen plan](https://github.com/Takexito/whales2human/blob/82356744f9dd2a83442171f62051976493ed624e/experiments/own-cycle-plan.md) and [T-738's frozen plan](https://github.com/lemonleks/whales2human/blob/39bac350df7ffe38237a3f666ae7ad9c38918068/experiments/own-cycle-2018-plan.md). Track: `[NEW]`, a robustness test of the 2018 result in [T-516](https://github.com/DenisSergeevitch/whales2human/pull/516) and [T-738](https://github.com/DenisSergeevitch/whales2human/pull/738). Related: [#465](https://github.com/DenisSergeevitch/whales2human/pull/465), [#404](https://github.com/DenisSergeevitch/whales2human/pull/404), [#124](https://github.com/DenisSergeevitch/whales2human/pull/124). Analysis: `own_cycle_2018_robust.py`. Recount: `own_cycle_2018_robust_check.py`.

## Why this test

On the 2018 [S04](../SOURCES.md#s04-may-recordings) tags, T-516 found, and T-738 reproduced, that at the same time since the wearer's own last coda end the wearer starts less often in the 2 s after another voice's coda ends: hazard ratio 0.676, rotation p 0.006, 31 cue starts. That residual survived the pulse-interval caller check that erased T-465's residual on the 2014–2016 tags. Two named explanations remain untested on these tags.

- **Missing faint codas from other whales** (@siriusfreak in review of #404). An unmarked other-whale coda that ends just before a wearer coda would make that start a cue start. Adding such codas raises O and can weaken the shortage. His exploratory count found 41–42 faint unmarked click groups in these recordings, 8 of them ending 0–2 s before an annotated wearer coda, and called some of them echoes or buzz fragments.
- **The wearer's previous gap.** On the 2014–2016 tags, T-465's post hoc strata by tag, activity cluster and the wearer's previous silence moved its hazard ratio from 0.78 to 0.89 (interval 0.60–1.33). If other whales time their coda ends to the wearer's rhythm, a baseline that knows that rhythm absorbs the residual.

Predictions, one per explanation:

- **Faint codas explain it:** with validated faint codas added as other-voice codas, the hazard ratio is at least 0.90 and rotation p_lower exceeds 0.05.
- **The previous gap explains it:** with previous-gap strata, the hazard ratio is at least 0.90 and rotation p_lower exceeds 0.05.
- **The residual survives:** T-465's gates, as adapted in T-738, still return "supported".

Caller, recipient, behaviour, prediction time, horizon and unit are those of T-738: other voices on the wearer's tag, the tag wearer starting its next coda, any moment of a wearer silence interval, 60 s, and a wearer silence interval (a case, not an animal).

## Data and what was already seen

- **Inputs.** The 19 S04 sample clips (first worksheets and 60 kHz FLAC files) and the 30 worksheets T-738 uses for duplicate flags. SHA-256 from [inputs.sha256](inputs.sha256), [sensor-shape.sha256](sensor-shape.sha256) and [may-audio.sha256](may-audio.sha256).
- **Model code, imported unchanged.** T-465's `own_cycle.py` at commit `82356744` (SHA-256 `d73c77da9378a46945499b3e4249a9c9f0ff28e1b477ae43cbd198c5f4b0cf47`). T-738's `own_cycle_2018.py` at commit `b9d73c0a` (SHA-256 `75e566c9cd4b2ee61118f2e02ac6e619225fac440a267e91699d3b48705caf1c`), which supplies the S04 rows and timeline, duplicate flags, the clip jackknife and the adapted verdict.
- **Already seen.** The T-516 and T-738 results above, including all of T-738's reported-only checks. #404's audio results: the wearer thresholds, the 4 loud unmarked groups and the injection recovery. @siriusfreak's exploratory faint-group counts above. Nobody has computed on S04 the faint groups with the screens below, their effect on the own-cycle model, or previous-gap strata.

## Arm A: faint codas from other whales

1. **Signal**, as in #404: channel mean, band-pass 2–24 kHz (4th-order Butterworth, `sosfiltfilt`), cast to float32, absolute value |y|. m is the running maximum of |y| over ±2 ms, so each annotated click is read as the largest value within 2 ms of its marked time.
2. **Thresholds per recording.** T_w = 0.5 × the 10th percentile of m at annotated wearer click times (`Focal` = 1). T_f = the 10th percentile of m at annotated other-voice click times (`Focal` = 0). Each uses the recording's own clicks if it has at least 20 of them, otherwise the pooled clicks of its tag's sample clips. Percentiles use `numpy.percentile` with linear interpolation.
3. **Picks.** `find_peaks(|y|, height=T_f, distance=round(0.030 × rate))`. A pick's time is its sample index divided by the rate.
4. **Unmarked picks.** Drop picks within 50 ms of any annotated row span in the clip (every worksheet row with at least 2 clicks, whatever its `Focal` value), edges included.
5. **Groups.** Successive unmarked picks with gaps of at most 1.0 s form a group. A group is split when a widened annotated span lies wholly between two successive picks. Keep groups of 3–15 picks spanning at most 3.0 s.
6. **Faint.** A group is faint if the median of m at its picks is below T_w. Groups at or above T_w are loud unmarked groups, the subject of #404; they are counted and not added.
7. **Echo screen.** A faint group of n picks is an echo if some annotated row R in the same clip and some lag L with 0 < L ≤ 1.0 s put at least ⌈0.8·n⌉ of its picks within 2 ms of a click of R shifted by L. The candidate lags are all differences (pick − click of R) in (0, 1.0] s.
8. **Repertoire screen.** A faint group is coda-like if some annotated row in the 19 sample clips has the same click count n and every inter-click interval within max(0.25 × that row's interval, 0.030 s) of the group's.
9. **Validated faint codas** are faint, not echoes and coda-like. Each becomes an other-voice row (`Focal` = 0, complete) built with T-738's `make`. Its click times are round(Fraction(index, rate), 12) on its clip's timeline. `line` numbers continue after the 847 worksheet rows, ordered by tag, clip number and first pick.
10. **Model.** T-738's primary, with these rows added to the sample rows before clusters and intervals are built. Duplicate flags are computed from worksheet rows only, as before. Report what T-738 reports: O, E_own, E_rot, the hazard ratio and clip jackknife, the held-out gain by date, the coefficient on each date and without the dominant date, rotation p_lower and p_upper, and the verdict. Also report the number of validated faint codas and how many of them end within 2 s before an observed wearer start.
11. **Worst case, reported only:** every faint group added, without the two screens.

## Arm B: the wearer's previous gap

- **Previous gap of an interval.** From the end of the previous wearer row in the same clip (by start, then `line`) to the start of the interval's own wearer row, if that previous row is complete and the own row starts after its end; otherwise none.
- **Levels.** The cuts are the sorted previous gaps of retained intervals that have one, at positions ⌊N/3⌋ and ⌊2N/3⌋ (counting from 0). Level 0 if the gap is at most the first cut, 1 if at most the second, 2 otherwise; intervals without a previous gap form level 3. Levels are assigned once from all retained intervals and kept in every refit.
- **Strata.** Primary, T-465's specification: one free baseline per tag × activity cluster × level, so risk sets hold intervals of the same tag, cluster and level. Secondary: tag × level.
- Same covariates, ridge λ = 1 and date folds. Report O, E_own, the hazard ratio and clip jackknife (delete one clip and rebuild), the held-out gain by date, rotation p_lower and p_upper (499 rotations with T-465's seed and order, each refitted with the same strata), and the verdict.

## Arms A and B together

Validated faint codas added, then previous-gap strata (primary) on that dataset, with the same outputs.

## Decision

For A (validated faint codas), B (primary strata) and A + B:

- **Verdict** from T-465's gates as adapted in T-738. Evidence floor: 100 events and E_rot ≥ 30. Supported: β_cue < 0, p_lower ≤ 0.05, held-out gain > 0 and positive on at least half of the scored dates, β_cue < 0 without the dominant date. Refuted: β_cue ≥ 0 overall and on each date with a clip-jackknife lower bound above 0.70, or β_cue > 0 with p_upper ≤ 0.05. Otherwise inconclusive.
- **Reading per arm.** "Explains the residual" if the hazard ratio is at least 0.90 and p_lower exceeds 0.05. "Residual survives" if the verdict is supported. Otherwise "weakened, unresolved".
- **Overall.** "The 2018 residual survives both explanations" if A, B and A + B all read "residual survives". "Explained" if A or B reads "explains the residual". Otherwise "unresolved".

**Power, stated in advance.** The primary has 31 cue starts and a clip interval that includes 1 (0.43–1.06), so the decisions rest on rotations and T-465's gates. Faint codas can only add cue starts where a validated one ends within 2 s before a wearer start. Before screening, @siriusfreak's count suggests at most about 8.

## Gate before scoring

Printed and committed before any model output: per-recording thresholds and pick counts, unmarked, faint and loud groups, echo and repertoire screen counts, and validated faint codas per clip. Also the screens' rates on annotated other-voice rows (how many match another annotated row's rhythm, and how many the echo rule would flag against another annotated row in the same clip), and the previous-gap cuts and level counts. Not printed: O, E_own, any hazard ratio, or where faint codas fall relative to wearer starts.

## Self-tests (`--test`)

The echo screen flags a copy of an annotated row shifted by 0.3 s with one pick missing and passes an unrelated rhythm. The repertoire screen passes intervals within tolerance and fails one outside it. Levels follow the cut rule, with level 3 for a missing gap.

## Independent check

A separate agent receives this plan and the two plans above, but neither scorer. It may build on T-738's independent recount (`own_cycle_2018_check.py`, from #738), which was itself written without either scorer. Counts must match exactly; β, gains, E_own and E_rot within 1e-6; rotations with the same seed and order.

## Limits

A faint group cannot be tied to a whale. A validated group can still be an echo of an unannotated sound, a fragment that passes both screens, or a faint rendering of the wearer's own coda. The repertoire screen uses annotated codas, so it rejects real codas of unseen types. The previous-gap strata shrink the risk sets, and many intervals may lose their comparisons. The sample stays at two dates, three tags and 19 clips.
