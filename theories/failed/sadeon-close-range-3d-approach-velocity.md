# T-5717 · Does a nearby (<3 km) neighbour's click-pace speedup cause physical 3D Euclidean approach beyond own 3D closing velocity and an unheard-future control?

**Verdict: `NOT_SUPPORTED`.** Across `4,061` directed 4-minute simultaneous whale quads (`62` `(recorder, day)` clusters across `2` calibrated Atlantic seafloor sites in `experiments/whale-minutes/`, `T-2986`), for nearby 3D-localized pairs (dist3d <= 3,000 m, and <= 2,000 m in G3), does Whale A's prior click-pace shift ln(iv_A(t)/iv_A(t-1)) predict Whale B's next-minute 3D Euclidean closing velocity (m/min) toward A's fixed minute-t 3D position beyond B's own prior 3D closing velocity and unheard-future ln(iv_A(t+2)/iv_A(t+1))? On `P1`, pooled out-of-fold causal MSE gain is **`-0.0530%`** (`95% cluster-bootstrap CI [-0.1367%, +0.0104%]`, quad-weighted sign-flip `p = 0.1812`), unheard-future control is `+0.1002%` (`p = 0.2325`), and net causal minus unheard-future is `-0.1532%` (`p = 0.1381`). A built-in planted-signal power check (`y_planted = y + 0.10 * x_causal` on the real `P1` quads) yields **`+0.7777%`** causal gain (`95% CI [+0.1697%, +1.5912%]`, `p = 0.0160`) and **`+0.6814%`** net gain (`p = 0.0371`), tightly ruling out even a 10% linear coupling.

Owner: @kviz781 · PR: [#5717](https://github.com/DenisSergeevitch/whales2human/pull/5717) · Date: 2027-01-02 · Frozen plan: [plan.md](../../experiments/sadeon-close-range-3d-approach-velocity/plan.md)

## Results (Leave-One-Cluster-Out OLS, Quad-Weighted Cluster Sign-Flip)

| Slice | Quads | Clusters | Sites | Causal gain | 95% CI | `p_causal` | Concurrent | Future gain | Net (`C−F`) | `p_net` |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| **P1 (all paced, `angle >= 15°`)** | 4,061 | 62 | 2 | -0.0530% | `[-0.1367%, +0.0104%]` | 0.1812 | -0.0554% | +0.1002% | -0.1532% | 0.1381 |
| **G1 (confirmed `sperm` days)** | 3,066 | 49 | 2 | -0.0679% | `[-0.1082%, -0.0375%]` | 0.0010 | -0.0503% | +0.2789% | -0.3469% | 0.0207 |
| **G2 (distinct size `|dpulses| >= 0.5 ms`)** | 249 | 28 | 2 | -0.3002% | `[-1.3286%, -0.0690%]` | 0.0156 | -0.3599% | +0.6199% | -0.9201% | 0.1621 |
| **G3 (wide angle `>= 45°`)** | 2,730 | 58 | 2 | -0.0979% | `[-0.2341%, -0.0255%]` | 0.0070 | -0.0681% | +0.0436% | -0.1415% | 0.2190 |
| **G4 (leave-one-site-out)** | 4,061 | 5 | 2 | -0.0662% | `[-0.1566%, -0.0074%]` | 0.1264 | -0.1229% | +0.0465% | -0.1127% | 0.6205 |
| **Power check (`P1` + `0.10 * x_causal`)** | 4,061 | 62 | 2 | +0.7777% | `[+0.1697%, +1.5912%]` | 0.0160 | -0.0168% | +0.0963% | +0.6814% | 0.0371 |

- **Data integrity:** `days.csv` (LF-normalized) SHA-256 `9a61e5c85bd87e06…`, 96 `.csv.gz` tables manifest SHA-256 `bac440e42da7cd78…`.
- **Independent verification:** `check.py` (independent Cramer's rule solver, zero shared imports) matched `CHECK_PASS max_diff=1.148e-13`.

## Strongest limitation and next decisive test

- **Limitation:** One-minute seafloor bins smooth over sub-minute (< 30 s) foraging bursts or vocal reactions and do not separate silent whales.
- **Next decisive test:** Test close-range (<=2 km) 3D vertical depth following and close-range (<=2 km) click-pace following with quad-weighted cluster SSE savings.

## Replay

```bash
D=$(mktemp -d)
python3 experiments/sadeon-close-range-3d-approach-velocity/score.py --self-test
python3 experiments/sadeon-close-range-3d-approach-velocity/score.py --json-out "$D/out.json"
python3 experiments/sadeon-close-range-3d-approach-velocity/check.py --json-in "$D/out.json"
```
