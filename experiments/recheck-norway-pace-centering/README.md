# Earlier pace predictions depend on later observations under encounter centering

2026-12-29 · T-1171 · @SeiOkami with Codex · [#4753](https://github.com/DenisSergeevitch/whales2human/pull/4753) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/aceab09cc27828211d1753e3a8391d876b30888d/experiments/recheck-norway-pace-centering/plan.md)

Adding 0.01 log units to the later outcomes of each held encounter changed **2,772 of 2,772** earlier predictions with full-encounter centering. The maximum change was 0.0083051 log units. With an intercept fitted only on training encounters, **0 of 2,772** changed. Both fits used the same 4,774 selected 10-second pair rows from six previously scored [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic) encounters.

The [#1624 replication](../../theories/failed/norway-click-beat.md) calculates how well the other track predicts deviations from a retrospectively known encounter mean. An issue-time prediction in raw units would need that mean before the later outcomes arrive. A change in a later used predictor also changed all 2,772 earlier predictions for the corresponding centered fit. Changes to later columns absent from a model had zero effect. The two estimates answer questions with different information available.

## Score on the same rows

Gain is the reduction in summed squared error relative to B's previous change and current pace. The augmented model adds A's previous change and current pace. Each date is predicted using the other five.

| Encounter | Rows | Full-encounter centering | Training-only intercept |
| --- | ---: | ---: | ---: |
| 2023-12-01 | 809 | −0.0118% | +0.5454% |
| 2023-12-19 | 59 | −0.1441% | −1.4319% |
| 2023-12-24 | 6 | +1.7140% | +2.4608% |
| 2023-12-29 | 601 | −0.0122% | +0.3737% |
| 2024-01-01 | 216 | +0.2267% | +0.1183% |
| 2024-01-11 | 3,083 | −0.0896% | −0.2348% |
| Row-weighted encounter gain | 4,774 | **−0.0508%** | **−0.0214%** |
| Equal-encounter gain | 6 dates | +0.2805% | +0.3053% |

Pooled baseline and augmented MSE were 0.011874236 and 0.011880689 for centered deviations, and 0.012649193 and 0.012653105 in raw units. Adding A raised squared error on 2,436/4,774 centered rows and 2,391/4,774 raw rows. The row-weighted ranges when omitting one date from fixed scores were −0.0639% to +0.0200% and −0.1370% to +0.3676%. The largest date supplies 3,083 rows. The equal-date result gives the six-row date the same weight. These are descriptive checks on reused data. [#4541](https://github.com/DenisSergeevitch/whales2human/pull/4541) examines encounter omissions.

All rows passed the pinned table checks. The gain signs agree under both pooled weighting schemes. The input table requires a later click-pace jump screen and inherits retrospective tracking and echo exclusions. Even the raw fit cannot establish performance across all issue-time opportunities. A shared dive state, common prey or tracking effects could account for pace similarity. A prospective test needs track assignments and eligibility frozen at issue on new synchronized array encounters.

## Replay

Run from the repository root with Git, Python 3 and NumPy. Verified on Python 3.11.9 and NumPy 1.26.4.

```sh
python -I experiments/recheck-norway-pace-centering/score.py
python -I experiments/recheck-norway-pace-centering/check.py
```

The independent checker fits the models by QR and recomputes losses. A suffix label edit shifts the held mean by 0.01 times the fraction of rows edited. A used predictor edit shifts an early centered prediction by minus its coefficient times that same quantity. The checker verifies those effects and prints `PASS: 4774 rows, 6 encounters, QR losses and analytic suffix effects agree`. To save the case-level misses privately, pass `--misses` and a local output path to the score. The pinned table was derived by the #1624 team from Rychen et al.'s CC BY 4.0 WhaleSonic recordings.
