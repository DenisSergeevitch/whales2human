# T-5715 · Does a neighbour's unsigned horizontal turn magnitude predict a sperm whale's next-minute maneuver intensity beyond own turn magnitude and an unheard-future control?

**Verdict: `NOT_SUPPORTED`.** Across `19,569` directed 4-minute simultaneous whale quads (`345` `(recorder, day)` clusters across `8` calibrated Atlantic seafloor sites in `experiments/whale-minutes/`, `T-2986`), does Whale A's prior unsigned turn magnitude |dtheta_A(t)| predict Whale B's next-minute unsigned turn magnitude |dtheta_B(t+1)| beyond B's own prior turn magnitude |dtheta_B(t)| and unheard-future |dtheta_A(t+2)|? On `P1`, pooled out-of-fold causal MSE gain is **`+0.2624%`** (`95% cluster-bootstrap CI [-0.3143%, +0.6305%]`, quad-weighted sign-flip `p = 0.3654`), unheard-future control is `+0.6869%` (`p = 0.0046`), and net causal minus unheard-future is `-0.4246%` (`p = 0.0109`). A built-in planted-signal power check (`y_planted = y + 0.10 * x_causal` on the real `P1` quads) yields **`+4.1451%`** causal gain (`95% CI [+3.1924%, +5.9336%]`, `p = 0.0001`) and **`+2.1511%`** net gain (`p = 0.0001`), tightly ruling out even a 10% linear coupling.

Owner: @kviz781 · PR: [#5715](https://github.com/DenisSergeevitch/whales2human/pull/5715) · Date: 2027-01-02 · Frozen plan: [plan.md](../../experiments/sadeon-causal-vs-future-turn-magnitude/plan.md)

## Results (Leave-One-Cluster-Out OLS, Quad-Weighted Cluster Sign-Flip)

| Slice | Quads | Clusters | Sites | Causal gain | 95% CI | `p_causal` | Concurrent | Future gain | Net (`C−F`) | `p_net` |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| **P1 (all paced, `angle >= 15°`)** | 19,569 | 345 | 8 | +0.2624% | `[-0.3143%, +0.6305%]` | 0.3654 | +0.4634% | +0.6869% | -0.4246% | 0.0109 |
| **G1 (confirmed `sperm` days)** | 14,358 | 301 | 8 | +0.0847% | `[-1.0547%, +0.7436%]` | 0.9999 | +0.3899% | +0.5600% | -0.4753% | 0.2192 |
| **G2 (distinct size `|dpulses| >= 0.5 ms`)** | 2,044 | 168 | 7 | -0.8879% | `[-3.9457%, +1.2095%]` | 0.9980 | +0.0898% | +0.1616% | -1.0495% | 0.6019 |
| **G3 (wide angle `>= 45°`)** | 8,927 | 230 | 8 | +0.0955% | `[-0.6216%, +0.5615%]` | 0.9307 | +0.2806% | +0.5211% | -0.4257% | 0.0371 |
| **G4 (leave-one-site-out)** | 19,569 | 8 | 8 | +0.4262% | `[-1.1232%, +1.2523%]` | 0.2550 | +1.0075% | +1.3744% | -0.9482% | 0.1004 |
| **Power check (`P1` + `0.10 * x_causal`)** | 19,569 | 345 | 8 | +4.1451% | `[+3.1924%, +5.9336%]` | 0.0001 | +1.9627% | +1.9940% | +2.1511% | 0.0001 |

- **Data integrity:** `days.csv` (LF-normalized) SHA-256 `9a61e5c85bd87e06…`, 96 `.csv.gz` tables manifest SHA-256 `bac440e42da7cd78…`.
- **Independent verification:** `check.py` (independent Cramer's rule solver, zero shared imports) matched `CHECK_PASS max_diff=2.193e-12`.

## Strongest limitation and next decisive test

- **Limitation:** One-minute seafloor bins smooth over sub-minute (< 30 s) foraging bursts or vocal reactions and do not separate silent whales.
- **Next decisive test:** Test synchronized multi-tag (depth + magnetometer heading + audio) or two-array 3D datasets (issue #1062) to resolve sub-minute maneuver responses.

## Replay

```bash
D=$(mktemp -d)
python3 experiments/sadeon-causal-vs-future-turn-magnitude/score.py --self-test
python3 experiments/sadeon-causal-vs-future-turn-magnitude/score.py --json-out "$D/out.json"
python3 experiments/sadeon-causal-vs-future-turn-magnitude/check.py --json-in "$D/out.json"
```
