# T-5720 · Does a nearby (<=2 km) neighbour's click-pace shift predict a sperm whale's next-minute click-pace shift beyond own pace shift and an unheard-future control?

**Verdict: `NOT_SUPPORTED`.** Across `3,254` directed 4-minute simultaneous whale quads (`61` `(recorder, day)` clusters across `2` calibrated Atlantic seafloor sites in `experiments/whale-minutes/`, `T-2986`), restricting strictly to physically nearby 3D-localized pairs (dist3d <= 2,000 m, and <= 1,000 m in G3), does Whale A's prior click-pace shift ln(iv_A(t)/iv_A(t-1)) predict Whale B's next-minute click-pace shift ln(iv_B(t+1)/iv_B(t)) beyond B's own prior pace shift and unheard-future ln(iv_A(t+2)/iv_A(t+1))? On `P1`, pooled out-of-fold causal MSE gain is **`-0.0854%`** (`95% cluster-bootstrap CI [-0.1619%, -0.0162%]`, quad-weighted sign-flip `p = 0.0304`), unheard-future control is `-0.2088%` (`p = 0.0136`), and net causal minus unheard-future is `+0.1235%` (`p = 0.2656`). A built-in planted-signal power check (`y_planted = y + 0.10 * x_causal` on the real `P1` quads) yields **`+1.2000%`** causal gain (`95% CI [+0.3247%, +2.1361%]`, `p = 0.0124`) and **`+1.3963%`** net gain (`p = 0.0059`), tightly ruling out even a 10% linear coupling.

Owner: @kviz781 · PR: [#5720](https://github.com/DenisSergeevitch/whales2human/pull/5720) · Date: 2027-01-02 · Frozen plan: [plan.md](../../experiments/sadeon-close-range-3d-pace-following/plan.md)

## Results (Leave-One-Cluster-Out OLS, Quad-Weighted Cluster Sign-Flip)

| Slice | Quads | Clusters | Sites | Causal gain | 95% CI | `p_causal` | Concurrent | Future gain | Net (`C−F`) | `p_net` |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| **P1 (all paced, `angle >= 15°`)** | 3,254 | 61 | 2 | -0.0854% | `[-0.1619%, -0.0162%]` | 0.0304 | -0.1713% | -0.2088% | +0.1235% | 0.2656 |
| **G1 (confirmed `sperm` days)** | 2,432 | 50 | 2 | -0.1455% | `[-0.2663%, -0.0330%]` | 0.0271 | -0.2315% | -0.2762% | +0.1307% | 0.4607 |
| **G2 (distinct size `|dpulses| >= 0.5 ms`)** | 192 | 26 | 1 | -0.2909% | `[-6.3486%, +4.1471%]` | 0.9302 | -2.6118% | -0.6026% | +0.3117% | 0.8767 |
| **G3 (wide angle `>= 45°`)** | 676 | 44 | 1 | +0.1725% | `[-0.7416%, +1.0583%]` | 0.7061 | -0.3206% | +0.3210% | -0.1485% | 0.8762 |
| **G4 (leave-one-site-out)** | 3,254 | 5 | 2 | -0.1862% | `[-0.2819%, +0.0097%]` | 0.2525 | -0.0697% | -0.1175% | -0.0687% | 0.5038 |
| **Power check (`P1` + `0.10 * x_causal`)** | 3,254 | 61 | 2 | +1.2000% | `[+0.3247%, +2.1361%]` | 0.0124 | -0.0111% | -0.1963% | +1.3963% | 0.0059 |

- **Data integrity:** `days.csv` (LF-normalized) SHA-256 `9a61e5c85bd87e06…`, 96 `.csv.gz` tables manifest SHA-256 `bac440e42da7cd78…`.
- **Independent verification:** `check.py` (independent Cramer's rule solver, zero shared imports) matched `CHECK_PASS max_diff=6.720e-14`.

## Strongest limitation and next decisive test

- **Limitation:** One-minute seafloor bins smooth over sub-minute (< 30 s) foraging bursts or vocal reactions and do not separate silent whales.
- **Next decisive test:** Acquire synchronized multi-tag (depth + heading + audio) or two-array 3D datasets (issue #1062) to resolve sub-minute acoustic responses.

## Replay

```bash
D=$(mktemp -d)
python3 experiments/sadeon-close-range-3d-pace-following/score.py --self-test
python3 experiments/sadeon-close-range-3d-pace-following/score.py --json-out "$D/out.json"
python3 experiments/sadeon-close-range-3d-pace-following/check.py --json-in "$D/out.json"
```
