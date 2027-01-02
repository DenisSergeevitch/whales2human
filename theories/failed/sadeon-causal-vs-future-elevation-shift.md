# T-5699 · Does a neighbour's vertical elevation-angle shift predict a sperm whale's next-minute elevation shift beyond own vertical velocity and an unheard-future control?

**Verdict: `NOT_SUPPORTED`.** Across `19,117` directed 4-minute simultaneous whale quads (`338` `(recorder, day)` clusters across `8` calibrated Atlantic seafloor sites in `experiments/whale-minutes/`, `T-2986`), does Whale A's prior minute-to-minute vertical elevation-angle shift dh_A(t) (height, deg/min) predict Whale B's next-minute elevation shift dh_B(t+1) beyond B's own prior vertical velocity dh_B(t) and unheard-future dh_A(t+2)? On `P1`, pooled out-of-fold causal MSE gain is **`+0.0079%`** (`95% cluster-bootstrap CI [-0.0688%, +0.0916%]`, quad-weighted sign-flip `p = 0.8482`), unheard-future control is `-0.0216%` (`p = 0.1528`), and net causal minus unheard-future is `+0.0295%` (`p = 0.3844`). A built-in planted-signal power check (`y_planted = y + 0.10 * x_causal` on the real `P1` quads) yields **`+1.3169%`** causal gain (`95% CI [+0.8563%, +1.8778%]`, `p = 0.0001`) and **`+1.3278%`** net gain (`p = 0.0001`), tightly ruling out even a 10% linear coupling.

Owner: @kviz781 · PR: [#5699](https://github.com/DenisSergeevitch/whales2human/pull/5699) · Date: 2027-01-02 · Frozen plan: [plan.md](../../experiments/sadeon-causal-vs-future-elevation-shift/plan.md)

## Results (Leave-One-Cluster-Out OLS, Quad-Weighted Cluster Sign-Flip)

| Slice | Quads | Clusters | Sites | Causal gain | 95% CI | `p_causal` | Concurrent | Future gain | Net (`C−F`) | `p_net` |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| **P1 (all paced, `angle >= 15°`)** | 19,117 | 338 | 8 | +0.0079% | `[-0.0688%, +0.0916%]` | 0.8482 | +0.0402% | -0.0216% | +0.0295% | 0.3844 |
| **G1 (confirmed `sperm` days)** | 13,950 | 295 | 8 | +0.0643% | `[-0.1009%, +0.2192%]` | 0.4432 | -0.0183% | -0.0254% | +0.0897% | 0.1474 |
| **G2 (distinct size `|dpulses| >= 0.5 ms`)** | 1,960 | 168 | 7 | +0.0075% | `[-0.3724%, +0.3813%]` | 0.9694 | +0.0040% | -0.0961% | +0.1036% | 0.6181 |
| **G3 (wide angle `>= 45°`)** | 8,706 | 224 | 8 | +0.0298% | `[-0.1199%, +0.2201%]` | 0.7442 | +0.0206% | -0.0032% | +0.0330% | 0.7511 |
| **G4 (leave-one-site-out)** | 19,117 | 8 | 8 | +0.0297% | `[-0.0350%, +0.1464%]` | 0.1702 | -0.0252% | -0.0416% | +0.0713% | 0.1237 |
| **Power check (`P1` + `0.10 * x_causal`)** | 19,117 | 338 | 8 | +1.3169% | `[+0.8563%, +1.8778%]` | 0.0001 | +0.0280% | -0.0109% | +1.3278% | 0.0001 |

- **Data integrity:** `days.csv` (LF-normalized) SHA-256 `9a61e5c85bd87e06…`, 96 `.csv.gz` tables manifest SHA-256 `bac440e42da7cd78…`.
- **Independent verification:** `check.py` (independent Cramer's rule solver, zero shared imports) matched `CHECK_PASS max_diff=8.767e-12`.

## Strongest limitation and next decisive test

- **Limitation:** One-minute seafloor bins smooth over sub-minute (< 30 s) foraging bursts or vocal reactions and do not separate silent whales.
- **Next decisive test:** Test cross-channel click-activity-to-approach steering and 6-site male slow-click onset click-rate/pace shifts on calibrated T-2986 tracks.

## Replay

```bash
D=$(mktemp -d)
python3 experiments/sadeon-causal-vs-future-elevation-shift/score.py --self-test
python3 experiments/sadeon-causal-vs-future-elevation-shift/score.py --json-out "$D/out.json"
python3 experiments/sadeon-causal-vs-future-elevation-shift/check.py --json-in "$D/out.json"
```
