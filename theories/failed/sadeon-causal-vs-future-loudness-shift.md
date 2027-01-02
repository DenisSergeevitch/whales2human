# T-5697 · Does a neighbour's received loudness (beam/range) shift predict a sperm whale's next-minute loudness shift beyond own shift and an unheard-future control?

**Verdict: `NOT_SUPPORTED`.** Across `19,117` directed 4-minute simultaneous whale quads (`338` `(recorder, day)` clusters across `8` calibrated Atlantic seafloor sites in `experiments/whale-minutes/`, `T-2986`), does Whale A's prior received loudness shift dloud_A(t) (dB/min, reflecting directional beam turns and range shifts) predict Whale B's next-minute loudness shift dloud_B(t+1) beyond B's own prior shift dloud_B(t) and unheard-future dloud_A(t+2)? On `P1`, pooled out-of-fold causal MSE gain is **`+0.0113%`** (`95% cluster-bootstrap CI [-0.0407%, +0.0865%]`, quad-weighted sign-flip `p = 0.7208`), unheard-future control is `+0.0030%` (`p = 0.8907`), and net causal minus unheard-future is `+0.0083%` (`p = 0.7523`). A built-in planted-signal power check (`y_planted = y + 0.10 * x_causal` on the real `P1` quads) yields **`+1.5327%`** causal gain (`95% CI [+1.1519%, +2.0808%]`, `p = 0.0001`) and **`+1.5421%`** net gain (`p = 0.0001`), tightly ruling out even a 10% linear coupling.

Owner: @kviz781 · PR: [#5697](https://github.com/DenisSergeevitch/whales2human/pull/5697) · Date: 2027-01-02 · Frozen plan: [plan.md](../../experiments/sadeon-causal-vs-future-loudness-shift/plan.md)

## Results (Leave-One-Cluster-Out OLS, Quad-Weighted Cluster Sign-Flip)

| Slice | Quads | Clusters | Sites | Causal gain | 95% CI | `p_causal` | Concurrent | Future gain | Net (`C−F`) | `p_net` |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| **P1 (all paced, `angle >= 15°`)** | 19,117 | 338 | 8 | +0.0113% | `[-0.0407%, +0.0865%]` | 0.7208 | -0.0067% | +0.0030% | +0.0083% | 0.7523 |
| **G1 (confirmed `sperm` days)** | 13,950 | 295 | 8 | +0.0385% | `[-0.0558%, +0.1432%]` | 0.4315 | -0.0426% | +0.0092% | +0.0294% | 0.4880 |
| **G2 (distinct size `|dpulses| >= 0.5 ms`)** | 1,960 | 168 | 7 | -0.0618% | `[-0.3035%, +0.1549%]` | 0.5956 | -0.1124% | +0.0581% | -0.1199% | 0.4827 |
| **G3 (wide angle `>= 45°`)** | 8,706 | 224 | 8 | -0.0218% | `[-0.0363%, -0.0109%]` | 0.0001 | -0.0523% | -0.0058% | -0.0160% | 0.5696 |
| **G4 (leave-one-site-out)** | 19,117 | 8 | 8 | -0.0852% | `[-0.1288%, +0.4218%]` | 0.9912 | -0.6573% | -0.4247% | +0.3395% | 0.0454 |
| **Power check (`P1` + `0.10 * x_causal`)** | 19,117 | 338 | 8 | +1.5327% | `[+1.1519%, +2.0808%]` | 0.0001 | -0.0581% | -0.0094% | +1.5421% | 0.0001 |

- **Data integrity:** `days.csv` (LF-normalized) SHA-256 `9a61e5c85bd87e06…`, 96 `.csv.gz` tables manifest SHA-256 `bac440e42da7cd78…`.
- **Independent verification:** `check.py` (independent Cramer's rule solver, zero shared imports) matched `CHECK_PASS max_diff=3.160e-13`.

## Strongest limitation and next decisive test

- **Limitation:** One-minute seafloor bins smooth over sub-minute (< 30 s) foraging bursts or vocal reactions and do not separate silent whales.
- **Next decisive test:** Test multi-site male slow-click onsets on listener click-rate/pace and external ship-passage perturbations (Stage 5 Cause).

## Replay

```bash
D=$(mktemp -d)
python3 experiments/sadeon-causal-vs-future-loudness-shift/score.py --self-test
python3 experiments/sadeon-causal-vs-future-loudness-shift/score.py --json-out "$D/out.json"
python3 experiments/sadeon-causal-vs-future-loudness-shift/check.py --json-in "$D/out.json"
```
