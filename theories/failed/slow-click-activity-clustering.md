# T-3105 · Does a finished slow-click series forecast the arrangement of detected activity?

**The fixed forecast failed.** Among 337 direction windows with both active and inactive bins from 44 test weeks, the baseline Brier loss was 0.255313. Adding slow-click gap, scatter and count raised it to 0.260500. The gain was −0.005187 (whole-week 95% interval −0.018638 to +0.008395), against a required +0.010 and a shuffle cutoff of +0.007069.

@SeiOkami with OpenAI Codex · [#3105](https://github.com/DenisSergeevitch/whales2human/pull/3105) · [Frozen plan](../../experiments/recheck-slow-click-activity-clustering/plan.md), [first commit](https://github.com/SeiOkami/whales2human/commit/4ada007c278ed141f72e6f90dece29f9b495789b). All encounters were previously used.

## What the forecast distinguishes

[T-2874](https://github.com/DenisSergeevitch/whales2human/pull/2874) asked how many of the next six five-second bins contain detected usual-click activity. Three consecutive active bins and three alternating active bins gave the same score. T-3105 uses the same opportunity, cutoff and acoustic cue, then asks how the measured active bins are arranged at a fixed count. [T-2748](https://github.com/DenisSergeevitch/whales2human/pull/2748) compared the magnitude of changes around the first marked click. The two studies answer different questions.

For each selected marked direction, the forecast is made at the first five-second boundary strictly more than twenty seconds after the recorded end of the slow-click series. Both models forecast five clustering probabilities, one per hypothetical active-bin count from one to five. After the window, the evaluator scores the entry for the observed count. Clustering means fewer switches between detected activity and inactivity than the uniform-order mean at that count. This formulation removes differences in total activity from the loss, but conditioning can change the sample if cadence and detection both affect that total. Whole-recording bout and direction assignments also enter the exercise.

We reused [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks), the nine tables published by @abarsegov with Claude Code at [T-2038](https://github.com/DenisSergeevitch/whales2human/pull/2038) from University of New Hampshire and JASCO Applied Sciences (2025), NOAA NCEI [DOI 10.25921/3xxc-dy12](https://doi.org/10.25921/3xxc-dy12), found by @yesetsissenov. All nine hashes match T-2874. The NOAA landing page does not specify a license according to the source record. Only aggregate outcomes and original code are included here.

## Coverage and comparison

| Season | Attempted direction rows | Eligible windows | Informative windows / weeks | All inactive / all active |
| --- | ---: | ---: | ---: | ---: |
| 2023 training | 574 | 354 | 186 / 21 | 137 / 31 |
| 2022 test | 601 | 386 | 197 / 29 | 146 / 43 |
| 2024 test | 481 | 280 | 140 / 15 | 105 / 35 |

The absolute counts by realized active-bin count, from one to five, are 41, 38, 41, 45, 21 in training and 90, 84, 63, 46, 54 in test. The [aggregate output](../../experiments/recheck-slow-click-activity-clustering/result.json) records the full census. The filter rejects 18 directions by angular separation and another 618 direction attempts by historical support, and excludes one UTC week represented in two season files. Within all eligible windows, the largest absolute per-season Spearman correlation between any cue and the number of active bins was 0.130 (median gap in 2024). Of the 666 eligible test windows, 329 were wholly active or wholly inactive and hence lacked informative ordering.

| Test | Baseline Brier | With cue | Gain |
| --- | ---: | ---: | ---: |
| 2022 | 0.244507 | 0.242379 | +0.002128 |
| 2024 | 0.276206 | 0.295535 | −0.019330 |
| Pooled, equal weeks | 0.255313 | 0.260500 | **−0.005187** |
| Pooled, equal cases | 0.257111 | 0.260997 | −0.003886 |
| Clear bouts, 84 windows | 0.262114 | 0.275133 | −0.013019 |
| No other marked bout in the target, 324 windows | 0.259267 | 0.264586 | −0.005319 |

The baseline knew prior activity and temporal pattern, usual-click pace, other directions' measured activity, and recording and bout context. Of the 337 scored cases, 139 improved, 141 worsened and 57 tied. The range of gains omitting one week was −0.008669 to −0.002682, including −0.005703 without the largest week (26 cases).

Coarse month/duration shuffles reached at least the observed gain in 41 of 99 refits. In training and test, 97.6% and 98.4% of informative recordings had a second recording in their shuffle stratum. Among changed assignments the median and 95th percentile absolute log duration differences were 0.164 and 0.485. The placebo controls for broad context, with imperfect support for exact duration and cadence. The pre-bout comparison on 223 informative test windows gave Brier losses 0.322143 and 0.329889 (gain −0.007746). On the same eligible opportunity IDs but for the post-bout window, 194 were informative and the gain was −0.021576. The lead guard was supported and did not trigger because the lead gain was negative.

Coverage passed. Gain was below the preregistered floor, its interval included zero, 2024 worsened, deleting the largest week gave a negative gain, and observed gain was below the shuffle cutoff. Retire this forecast criterion.

## Sensitivity, limitations and next observation

At the observed activity amounts and grouping, an artificial change in clustering probability per training standard deviation of median gap passed the non-lead gates in 0/50 draws with zero plant (Wilson 95% interval 0–7.1%), 15/50 at +0.10 (19.1–43.8%), and 40/50 at +0.20 (67.0–88.8%). This assumes the fitted baseline, artificial week/recording effects and fixed coverage. Detection and assignment error and real changes in hunting could behave differently.

The four hydrophones report directions on a common clock. Shared prey, beam loss, geometry and retrospective selection may influence the marks. A zero bin is a lack of detected activity in this table. There is no independently identified listener, verified direct-path arrival time or kinematic record. Independent new encounters with these measurements would separate a recipient's behavior from changes in detectability. No discovery or progress check changed.

## Replay

From the repository root with NumPy and one BLAS thread:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -I -W error experiments/recheck-slow-click-activity-clustering/score.py git
python -I -W error experiments/recheck-slow-click-activity-clustering/check.py git
```

The positional argument `git` reads and hash-checks the existing blobs at `af56e2bf0`. A directory holding the same nine CSVs is also accepted. No network or external audio is needed. The optional scorer argument `--cases PATH` writes the complete opportunity list with both pre-cutoff forecast vectors to a private file.

The independent implementation reconstructs 1,020 post-bout and 646 lead opportunities and checks all 64 six-bit patterns, then uses weighted augmented SVD for held-season, lead and matched losses and the primary bootstrap and 99 shuffles. The largest discrepancy was 7.13e-15. In the scorer, flipping measurements from the cutoff onward changes all 1,020 target bit patterns and 916 active-bin totals without changing any selected IDs, inputs or forecast vectors. Complementing the bit pattern preserves the conditional clustering flag, so this guard establishes feature independence from altered counts and positions under fixed upstream labels.
