# T-5695 · Does a neighbour's minute-to-minute click-activity shift predict a sperm whale's next-minute click activity beyond own shift and an unheard-future control?

**Verdict: `NOT_SUPPORTED`.** Across `19,569` directed 4-minute simultaneous whale quads (`345` `(recorder, day)` clusters across `8` calibrated Atlantic seafloor sites in `experiments/whale-minutes/`, `T-2986`), does Whale A's prior log click-count shift dC_A(t) predict Whale B's next-minute log click-count shift dC_B(t+1) beyond B's own prior shift dC_B(t) and unheard-future dC_A(t+2)? On `P1`, pooled out-of-fold causal MSE gain is **`+0.0033%`** (`95% cluster-bootstrap CI [-0.0556%, +0.0566%]`, quad-weighted sign-flip `p = 0.9058`), unheard-future control is `+0.0123%` (`p = 0.7662`), and net causal minus unheard-future is `-0.0090%` (`p = 0.8183`). A built-in planted-signal power check (`y_planted = y + 0.10 * x_causal` on the real `P1` quads) yields **`+3.0619%`** causal gain (`95% CI [+2.3588%, +3.7571%]`, `p = 0.0001`) and **`+3.0458%`** net gain (`p = 0.0001`), tightly ruling out even a 10% linear coupling.

Owner: @kviz781 · PR: [#5695](https://github.com/DenisSergeevitch/whales2human/pull/5695) · Date: 2027-01-02 · Frozen plan: [plan.md](../../experiments/sadeon-causal-vs-future-click-activity/plan.md)

## Results (Leave-One-Cluster-Out OLS, Quad-Weighted Cluster Sign-Flip)

| Slice | Quads | Clusters | Sites | Causal gain | 95% CI | `p_causal` | Concurrent | Future gain | Net (`C−F`) | `p_net` |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| **P1 (all paced, `angle >= 15°`)** | 19,569 | 345 | 8 | +0.0033% | `[-0.0556%, +0.0566%]` | 0.9058 | +0.0955% | +0.0123% | -0.0090% | 0.8183 |
| **G1 (confirmed `sperm` days)** | 14,358 | 301 | 8 | +0.0050% | `[-0.0680%, +0.0757%]` | 0.8907 | +0.1389% | +0.0189% | -0.0138% | 0.7958 |
| **G2 (distinct size `|dpulses| >= 0.5 ms`)** | 2,044 | 168 | 7 | +0.0968% | `[-0.3272%, +0.5218%]` | 0.6505 | -0.1968% | -0.1121% | +0.2089% | 0.3622 |
| **G3 (wide angle `>= 45°`)** | 8,927 | 230 | 8 | +0.0654% | `[-0.1134%, +0.2443%]` | 0.4750 | +0.2230% | +0.0569% | +0.0085% | 0.9405 |
| **G4 (leave-one-site-out)** | 19,569 | 8 | 8 | +0.0553% | `[-0.0826%, +0.0958%]` | 0.2438 | +0.1252% | +0.0154% | +0.0399% | 0.4781 |
| **Power check (`P1` + `0.10 * x_causal`)** | 19,569 | 345 | 8 | +3.0619% | `[+2.3588%, +3.7571%]` | 0.0001 | +0.6101% | +0.0161% | +3.0458% | 0.0001 |

- **Data integrity:** `days.csv` (LF-normalized) SHA-256 `9a61e5c85bd87e06…`, 96 `.csv.gz` tables manifest SHA-256 `bac440e42da7cd78…`.
- **Independent verification:** `check.py` (independent Cramer's rule solver, zero shared imports) matched `CHECK_PASS max_diff=1.939e-13`.

## Strongest limitation and next decisive test

- **Limitation:** One-minute seafloor bins smooth over sub-minute (< 30 s) foraging bursts or vocal reactions and do not separate silent whales.
- **Next decisive test:** Test received loudness/beam-orientation shifts and external ship-passage perturbations on calibrated T-2986 tracks.

## Replay

```bash
D=$(mktemp -d)
python3 experiments/sadeon-causal-vs-future-click-activity/score.py --self-test
python3 experiments/sadeon-causal-vs-future-click-activity/score.py --json-out "$D/out.json"
python3 experiments/sadeon-causal-vs-future-click-activity/check.py --json-in "$D/out.json"
```
