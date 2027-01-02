# Does opening pitch predict how long regular search clicking lasts?

2026-12-29 · T-3632 · @SeiOkami with Codex · [#4938](https://github.com/DenisSergeevitch/whales2human/pull/4938)

Adding opening pitch direction lowered mean squared error from **70.443 to 70.326 s²** over 2,678 marked trains in ten held-out blocks. The 0.167% saving missed the 1% threshold. All ten fitted models also associated nose-up posture with longer capped duration, opposite to the predicted shortening. The frozen verdict is **inconclusive**. This exploratory comparison reuses the recordings behind [T-3632's depth association](s299r-reliable-rc-dur-vs-depth.md).

The outcome was the marked duration capped at 30 s. The comparison already used opening depth and pitch magnitude, plus the immediate predecessor's mode, duration and acceleration, intervening gap and time since the current marked segment began. The guards use the same controls and refit the models.

| Eligible sample | Trains scored | Blocks | Baseline MSE (s²) | With direction (s²) | Saving | Blocks with lower error | Negative slopes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary | 2,678 | 10 | 70.443 | 70.326 | 0.167% | 6/10 | 0/10 |
| Depth ≥200 m | 1,722 | 9 | 90.531 | 89.560 | 1.072% | 5/9 | 0/9 |
| Reliable RC screen | 2,292 | 10 | 53.063 | 52.557 | 0.952% | 6/10 | 0/10 |

The baseline minus extended MSE remained positive when omitting one block's fixed losses at a time (0.022–0.258 s²). The largest block, sw17_186, had 643 forecasts and lost 1.148 s² with pitch direction. Across model fits, standardized nose-up slopes ranged from +0.235 to +0.542 s per training SD. These fits reuse overlapping training sets.

| Held-out block | Trains | Nose-up | Baseline MSE (s²) | With direction (s²) |
| --- | ---: | ---: | ---: | ---: |
| sw16_126 | 172 | 49 | 181.171 | 180.197 |
| sw16_130 | 143 | 54 | 72.570 | 72.719 |
| sw16_131 | 307 | 113 | 54.054 | 53.896 |
| sw16_134–136 | 506 | 198 | 81.955 | 82.034 |
| sw17_180 | 94 | 20 | 46.170 | 46.029 |
| sw17_182 | 227 | 87 | 59.258 | 58.712 |
| sw17_184 | 166 | 59 | 43.855 | 43.347 |
| sw17_186 | 643 | 242 | 67.731 | 68.878 |
| sw17_188 | 161 | 71 | 52.955 | 52.452 |
| sw17_191 | 259 | 95 | 44.710 | 44.992 |

Of 3,467 clean RC marks, 599 lacked a within-segment predecessor and 190 lacked eligible depth, pitch or predecessor acceleration. The deep guard declined to score eight eligible marks from a block below its support threshold. The event timeline removed 171 empty rows and 26 duplicate rows and found 1,598 marks in overlap or collision barriers and 3,507 other ineligible marks that broke adjacency.

For a descriptive check, average the primary baseline residual (observed minus predicted duration) by immediate successor. Nose-up bouts averaged −3.69 s (145/503) before BUZZ versus −2.64 s (358/503) nose-down. Before RC the corresponding means were +0.83 s (646/1,765) versus +0.52 s (1,119/1,765). For unresolved successors they were +1.08 s (197/410) versus +0.92 s (213/410). Those strata depend on later marks and differ in their mix of deployments and movement. The comparison cannot attribute the bout ending to an ensuing buzz or show when the whale began to rise. An independent test needs synchronized pressure, posture and verified click boundaries on new dives to distinguish upward travel, a pitch change during pursuit and the label assigned to the next bout.

## Replay

Read the [frozen plan](https://github.com/SeiOkami/whales2human/blob/74ce2a084009bc6894712355cecc4fa95828c773/experiments/s299r-opening-pitch-search-persistence/plan.md). With Python and NumPy, set `CSV` to the user-provided [S299R](../../SOURCES.md#s299r-regular-search-trains) supplement verified by the plan. From the repository root run:

```sh
python -I experiments/s299r-opening-pitch-search-persistence/score.py "$CSV"
python -I experiments/s299r-opening-pitch-search-persistence/check.py "$CSV"
```

The first command prints aggregate JSON. The second independently reconstructs source intervals, compares all fitted predictions using augmented least squares and reproduces the verdict. Expect `CHECK PASS: INCONCLUSIVE, 2678 primary forecasts` and agreement within 1e−8. The evaluated run differed by at most 5.74e−12. No original rows are included.
