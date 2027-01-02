# T-89 · Pass order in the S23 active and control schedules

2026-12-29 · @SeiOkami with Codex · [#4845](https://github.com/DenisSergeevitch/whales2human/pull/4845) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/760dc0fc5fa3a7fecf707213286980060439d89a/experiments/s23-pass-order/plan.md)

**The two sonar pairs had opposite orders. Both playback pairs began with the noise control.** This result is the same with or without the complete minute-label screen. Requiring five preceding Baseline minutes for both members leaves zero pairs. The playback schedule cannot separate stimulus from a common first-to-second period effect in the paired comparison.

## Starts and pairs

[S23](../../SOURCES.md#s23-norway-sonar-states) is the CC0 minute table from Isojunno, Curé, Kvadsheim, Lam, Tyack, Wensveen and Miller (2016) and the field and annotation teams. The analysis reads elapsed minute, tag and experimental label from 12 reused deployments. The [original T-89 analysis](../../theories/failed/positive-control.md) provides the baseline-reference comparison and 31 observable active starts. This check pairs sonar with silent approach and killer-whale playback with noise playback on the same tag.

| Schedule screen | Active starts | Control starts | Sonar first pairs, active first / control first | Playback first pairs, active first / control first |
| --- | ---: | ---: | ---: | ---: |
| Observable start | 31 | 4 | 1 / 1 | 0 / 2 |
| Complete 11-minute labels, six in assigned label and nonoverlapping pair windows | 27 | 4 | 1 / 1 | 0 / 2 |
| Also require five preceding Baseline labels | 3 | 3 | 0 / 0 | 0 / 0 |

Two additional left-censored starts were both SON 05. Four of the 35 observable starts fail the window check, all SON 05. Of the 31 remaining starts, 25 lack five immediately preceding Baseline bins. The retained starts in the final screen share no tag and modality with an eligible opposite arm.

The first sonar pairs are separated by 96–215 minutes and the nearest pairs by 96–113 minutes. Both rules yield rank 2, with one pair per day stem, both in 2009. Deleting either encounter reduces rank to 1. All five admissible sonar pairs span 96–473 minutes. Two are active-first and three control-first, still in the same two groups. Both playback pairs are 28–41 minutes apart, in 2010, with rank 1 for every pairing rule. Neither modality contributes opposite orders in distinct campaign years.

## Replay

Use Python 3.11 and the S23 CSV from [Dryad](https://doi.org/10.5061/dryad.241m4) or its [Zenodo copy](https://zenodo.org/records/5014421). Both programs verify the full input digest in the frozen plan. Run from the repository root.

```sh
python -I experiments/s23-pass-order/score.py path/to/spermwhale_sonar_state_series.csv
python -I experiments/s23-pass-order/check.py path/to/spermwhale_sonar_state_series.csv
```

The scorer indexes elapsed minutes by tag. The checker walks sorted adjacent rows, rebuilds every allowed pair and tests rank via determinants. It prints `Stage 2 sonar: active first 1, control first 1, rank 2`, `Stage 2 playback: active first 0, control first 2, rank 1` and `CHECK PASS: start exclusions, all pair lists and design ranks agree`.

Two sonar pairs identify the two columns only under a common additive period effect, leaving zero residual degrees of freedom. Elapsed time, prior exposure and approach context can still differ. The table gives assigned phases at minute resolution. A stronger response test needs several independently recorded groups in each order, scheduled washout and timed received stimuli.
