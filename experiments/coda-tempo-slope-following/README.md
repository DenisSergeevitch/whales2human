# Experiment: Cross-Whale Within-Coda Tempo-Contour Slope Following (`coda-tempo-slope-following`)

- **Owner:** `@hstlx`
- **Plan commit (frozen before scoring):** `9b09da9be104b5fbe2ca49a0554bac6c6756ef66` (`plan.md`)
- **Pre-registered `S01` verdict:** `SUPPORTED` (all 4 pre-registered `S01` gates passed; **qualified by** strong time-symmetric future-mirror gain on `S01` and failed within-recording shuffle on `S05` frozen transfer — kept in `theories/current/`, not `discoveries/`)
- **Independent check:** `120/120` checks matched (`max_abs_diff = 1.092e-13`, standalone stdlib-only `check.py`)

## Summary of Results

| Dataset / Check | N events | Groups | MSE0 (listener only) | MSE1 (+ caller slope) | ΔMSE | Gain % | Pos. groups | Null / Control |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `S01` Primary LODO | 1,415 | 13 dates | 0.20890315 | 0.20193370 | +0.00696945 | +3.3362% | 11/13 | shuf `p=0.0010`, rot `p=0.0010` |
| `S01` Future mirror — heard past | 1,227 | 13 dates | 0.20430037 | 0.19676295 | +0.00753742 | +3.6894% | — | directional excess `+0.7369` pp |
| `S01` Future mirror — unheard future | 1,227 | 13 dates | 0.20430037 | 0.19826853 | +0.00603184 | +2.9525% | — | ~80% of gain is time-symmetric |
| `S01` LLDO (`-sw061`) | 834 | 12 dates | 0.18102006 | 0.17536252 | +0.00565754 | +3.1254% | 10/12 | survives removing largest date |
| `S01` Arrival margin (`>= 0.5 s`) | 1,231 | 13 dates | — | — | — | +3.4893% | — | survives travel-time guard |
| `S01` Fixed click count (`n_T == n_P`) | 1,151 | 13 dates | — | — | — | +1.0828% | — | ~2/3 of gain is click-count switching |
| `S05` Frozen transfer (zero refit) | 2,217 | 17 recs | 0.20036954 | 0.19513685 | +0.00523270 | +2.6115% | 14/17 | within-rec shuffle `p=0.2587` (fails) |

### Full-Data `S01` OLS Parameters (Frozen for `S05`)

- $M_0$: $\widehat{\Delta S} = -0.250124 - 0.427564\,S(P)$
- $M_1$: $\widehat{\Delta S} = -0.184796 - 0.474527\,S(P) + 0.156486\,S(O)$

### Counterexample Dates on `S01`

Two 2016 dates worsened under $M_1$: `sw133` ($n=68$, $\Delta\text{MSE} = -0.011282$, `-13.942%`) and `sw134` ($n=17$, $\Delta\text{MSE} = -0.010998$, `-5.374%`).

### Planted-Effect Power (`500` draws, seed `20261231`)

- $k = 0.00$: false-alarm rate `0.018` (`9/500`), mean gain `+0.002%`
- $k = 0.10$: power `0.950` (`475/500`), mean gain `+2.298%`
- $k \ge 0.20$: power `1.000` (`500/500`), including LLDO (`-sw061`) at $k = 0.30$ (`500/500`)

## Reproducibility

Download `S01/sperm-whale-dialogues.csv` (SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`) and `S05/Haifa_annotations.csv` (SHA-256 `a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7`) into `$W2H_DATA_DIR`, then run:

```sh
W2H_DATA_DIR=/path/to/data python3 -I experiments/coda-tempo-slope-following/score.py
W2H_DATA_DIR=/path/to/data python3 -I experiments/coda-tempo-slope-following/check.py
```

Expected files in this folder: `plan.md`, `score.py`, `check.py`, `results.json`, `output.txt`, `recount.txt`, `README.md`.
