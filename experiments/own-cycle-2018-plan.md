# Is the 2018 wearer shortage the wearer's own pause?

Frozen before any interval, hazard, cue count or expectation was computed on the S04 worksheets. Owner @lemonleks. Agent: omp with Claude Opus 5.5 as orchestrator; a separate subagent writes the independent recount from this plan and [T-465's frozen plan](https://github.com/Takexito/whales2human/blob/82356744f9dd2a83442171f62051976493ed624e/experiments/own-cycle-plan.md) alone. Track: `[NEW]`, a holdout of [T-465](https://github.com/DenisSergeevitch/whales2human/pull/465)'s own-cycle model. Related: [#124](https://github.com/DenisSergeevitch/whales2human/pull/124), [#404](https://github.com/DenisSergeevitch/whales2human/pull/404), [#208](https://github.com/DenisSergeevitch/whales2human/pull/208). Analysis: `own_cycle_2018.py`. Recount: `own_cycle_2018_check.py`.

## Why this test

On the 2014–2016 [S19A](../SOURCES.md#s19a-retagged-deployment) tags, T-465 found 135 wearer starts within 2 s after another voice's coda ended. Rotating the other voices predicts 293.0 (0.46×). Comparing moments at the same time since the wearer's own last coda ended predicts 157.5 (0.86×). Most of the rotation shortage is therefore the wearer's own pause after calling, and the remaining residual (hazard ratio 0.78) did not survive post hoc alternatives. T-465's next-test section asks for the same model on recordings it did not use, with wearer-mark completeness checked from audio.

The 2018 [S04](../SOURCES.md#s04-may-recordings) tags are the only tag recordings in this repository with wearer labels outside S19A. #404 checked their wearer marks against the audio: no unmarked wearer coda 0–2 s after another whale's coda, with a click-by-click check that recovers 447 of 448 planted codas. On these tags T-124 reported the wearer's quick replies at 28 against 44.5 expected (O/E 0.63) from a within-bout shuffle.

- **Own pause.** At the same elapsed time since its own last coda end, the wearer is no less likely to start in the 2 s after another coda ends. The 2018 shortage against rotations is then mostly the own-clock correction.
- **Waiting.** The shortage remains at matched own time.

Caller: other voices (`Focal` = 0) on the wearer's tag. Recipient and behaviour: the tag wearer (`Focal` = 1) starting its next coda. Prediction time t: any moment of a wearer silence interval; only codas finished by t enter. Horizon: 60 s. Unit: a wearer silence interval, a case and not an animal. Expected direction under waiting: a hazard ratio below 1 for the cue. Strongest rival: the wearer's own calling cycle, which is the model's free baseline.

## Data and what was already seen

- **Worksheets.** S04 first worksheets. Cases come only from the 19 clips with `Focal` labels in the S04 sample: sw140a 2, 3, 15, 16; sw140b 11, 12, 13, 14, 25, 27; sw143a 1–9. The overlapping views sw140b 19, 21 and 26, omitted from the sample ([inventory](README.md#other-recordings)), and the unlabelled sw140b clips 7, 8, 28, 30, 31, 33, 36 and 38 enter only the duplicate flags. SHA-256 from [inputs.sha256](inputs.sha256) (27 files) and [sensor-shape.sha256](sensor-shape.sha256) (19, 21, 26), checked before parsing.
- **Dates.** sw140a and sw140b: 2018-05-20. sw143a: 2018-05-23.
- **Model code.** T-465's `own_cycle.py` at commit `82356744` (SHA-256 `d73c77da9378a46945499b3e4249a9c9f0ff28e1b477ae43cbd198c5f4b0cf47`), fetched from #465 and imported unchanged.
- **Already seen.** T-124's 2018 counts. #404's audio audit, including T-124's quick replies per tag (1 vs 5.8, 16 vs 23.6, 11 vs 15.1). Our [T-343](https://github.com/DenisSergeevitch/whales2human/pull/343) 10 s silences on sw140b. T-465's S19A results. For this plan we read only worksheet properties: 274 wearer and 241 other rows in the 19 clips, at most 27 clicks per row there, an IPI on every other row, and click times with up to 17 decimals. No interval, hazard, cue count or expectation has been computed on S04.

## Rows and timeline

- Rows with at least 2 click times (columns 5 onward). Each time is rounded to 12 decimals, `round(Fraction(repr(v)), 12)`, so that every rotation offset stays an exact integer in T-465's time units.
- Each clip is a separate recording. On its tag's timeline, clip number c is shifted by c × 10,000 s, so no cluster, 60 s window or rotation can cross a clip.
- Rows are built with T-465's `make_row`: n = click count, gaps = successive differences, complete if n ≤ 40 and every gap is positive; focal 1, 0 or unknown from the `Focal` column; date from the tag; ipi = the `IPI [ms]` value as an exact fraction, or none. `line` numbers the rows 1, 2, … over the 30 worksheets, ordered by tag, clip number and worksheet row.

## Model: T-465's frozen model with three stated changes

Everything else is as in T-465's frozen plan: wearer silence intervals (from a complete wearer end to the next wearer start, at most 60 s, censored at the end of the 30 s activity cluster and at blocked spans), the cue z (a complete other coda ended in (t − 2, t]), the covariates a and w, one free baseline per tag, ridge λ = 1, the Newton fit, the leave-one-date-out held-out gain, and 499 rotations from `random.Random(20261221)` (rotation-major, then tag, then cluster in start order; clusters with L = 0 take no draw, as #465 clarified).

1. **Duplicate flags** use the censor rule that #465 adopted after review (`censor_flags=True`), because the frozen rule used marks after the prediction time. Flags are computed over all 30 worksheets; intervals come only from the 19 sample clips.
2. **Uncertainty unit.** With two dates a date jackknife is degenerate. The jackknife deletes one clip at a time (clips with at least one event), refits and uses T-465's formula. The held-out gain stays leave-one-date-out.
3. **Evidence floor.** The floor uses the rotation expectation E_rot, which does not depend on the observed alignment, instead of the observed cue count.

## Primary reading: how much of the 2018 shortage is the own clock

- O, E_own and E_rot as in T-465, with per-event parts: O_i = z at the event; E_own_i = mean of z over its risk set; E_rot_i = mean over the 499 rotations of z at the event.
- The own-clock share is s = (E_rot − E_own)/(E_rot − O). s ≥ 0.5 exactly when Δ = Σ_i (O_i − 2·E_own_i + E_rot_i) ≥ 0: the deficit left at matched own time is no larger than the own-clock correction.
- **Interval for Δ.** Clip bootstrap: 2,000 resamples from `random.Random(20261222)`. Each resample draws 19 clips with replacement from the 19 sample clips in the order listed above and sums Δ over them, with multiplicity. The 95% interval is the sorted values at positions 50 and 1949 (counting from 0).
- **Premise.** O < E_rot, with rotation p = (1 + number of rotations whose cue count ≤ O)/500 ≤ 0.05.
- **Reading.** If the premise fails: no 2018 shortage against rotations under this definition. Otherwise, the Δ interval above 0 and Δ ≥ 0 on each date: **mostly the own pause**, as on S19A. The interval below 0 and Δ < 0 on each date: **mostly not the own pause**. Anything else: **share undetermined**.

## Residual verdict: T-465's gates, adapted

1. **Evidence gap** if there are fewer than 100 events or E_rot < 30.
2. **Supported (waiting)** only if β_cue < 0, rotation p_lower ≤ 0.05, held-out gain > 0, gain > 0 on at least half of the scored dates (≥ 10 events), and β_cue < 0 when refitted without the date with most events.
3. **Refuted** if β_cue ≥ 0 overall and in a fit on each date alone, and the clip-jackknife lower bound of the hazard ratio exceeds 0.70; or if β_cue > 0 with p_upper ≤ 0.05.
4. Otherwise **inconclusive**.

**Power, stated in advance.** T-124 counted 28 voice-checked quick replies here, so we expect roughly 30–40 cue events. That can support only a strong residual (a hazard ratio near 0.55 or below) and refute only if the estimate is near or above 1. The residual of 0.78 that T-465 reports cannot be resolved here. The primary reading has power only if the own-clock correction E_rot − E_own is large; on S19A it was 46% of E_rot.

## Reported, not decisive

Fixed now, from T-465's next-test list, each alone and all three together:

- the cue window (0.25, 2];
- the running covariate: an other coda started by t and not yet ended (T-465's `running`);
- other codas within 0.10 ms of the wearer's IPI signature removed from the cue. The signature is the median IPI of the tag's wearer rows in its other sample clips (at least 10 rows; none from the clip itself).

Also T-465's same-cluster risk sets. For each: O, E_own, hazard ratio and clip-jackknife interval. Per tag and per date: intervals, events, O, E_own, E_rot and Δ. All exclusion reasons, reconciled.

## Self-tests (`--test`)

T-465's own self-tests pass in this environment. Clip offsets keep every cluster and 60 s window inside one clip. The bootstrap gives the same interval twice from its seed. Δ equals O − 2·E_own + E_rot.

## Independent check

A separate agent receives this plan and T-465's frozen plan, not the code of either, and writes `own_cycle_2018_check.py` with the standard library and xlrd. Counts must match exactly; β, gains, E_own, E_rot and Δ within 1e-6; the rotations and the bootstrap use the same seeds and order.

## Limits

Two dates, three tags and 19 clips. sw140a and sw140b were within metres of each other and recorded some of the same codas. Clips are short, so the 60 s history is truncated near clip starts. Wearer starts come from annotation, and #404's audit covers voice-checked wearer codas in the quick window only. Timing cannot show who adjusts. Cases are not animals.
