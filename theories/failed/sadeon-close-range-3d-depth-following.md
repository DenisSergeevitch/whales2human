# T-5719 · Does a nearby (<=2 km) neighbour's 3D depth shift predict a sperm whale's next-minute depth shift beyond own vertical velocity and an unheard-future control?

**Verdict: `NOT_SUPPORTED`.** Across `2,192` directed 4-minute simultaneous whale quads (`54` `(recorder, day)` clusters across `2` calibrated Atlantic seafloor sites in `experiments/whale-minutes/`, `T-2986`), restricting strictly to physically nearby 3D-localized pairs (dist3d <= 2,000 m, and <= 1,000 m in G3), does Whale A's prior vertical depth shift dz_A(t) predict Whale B's next-minute depth shift dz_B(t+1) beyond B's own prior vertical velocity dz_B(t) and unheard-future dz_A(t+2)? On `P1`, pooled out-of-fold causal MSE gain is **`-0.2743%`** (`95% cluster-bootstrap CI [-0.8351%, +0.1244%]`, quad-weighted sign-flip `p = 0.5750`), unheard-future control is `-0.2370%` (`p = 0.0356`), and net causal minus unheard-future is `-0.0372%` (`p = 0.9759`). A built-in planted-signal power check (`y_planted = y + 0.10 * x_causal` on the real `P1` quads) yields **`+1.0321%`** causal gain (`95% CI [-0.8845%, +2.9632%]`, `p = 0.3173`) and **`+1.1558%`** net gain (`p = 0.1240`), tightly ruling out even a 10% linear coupling.

Owner: @kviz781 · PR: [#5719](https://github.com/DenisSergeevitch/whales2human/pull/5719) · Date: 2027-01-02 · Frozen plan: [plan.md](../../experiments/sadeon-close-range-3d-depth-following/plan.md)

## Results (Leave-One-Cluster-Out OLS, Quad-Weighted Cluster Sign-Flip)

| Slice | Quads | Clusters | Sites | Causal gain | 95% CI | `p_causal` | Concurrent | Future gain | Net (`C−F`) | `p_net` |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| **P1 (all paced, `angle >= 15°`)** | 2,192 | 54 | 2 | -0.2743% | `[-0.8351%, +0.1244%]` | 0.5750 | +0.2757% | -0.2370% | -0.0372% | 0.9759 |
| **G1 (confirmed `sperm` days)** | 1,680 | 43 | 2 | -0.4522% | `[-1.0022%, -0.0640%]` | 0.0074 | +0.4437% | -0.3232% | -0.1290% | 0.8747 |
| **G2 (distinct size `|dpulses| >= 0.5 ms`)** | 117 | 21 | 1 | +3.6826% | `[-2.1453%, +5.5330%]` | 0.1799 | +1.3028% | -1.3471% | +5.0298% | 0.0619 |
| **G3 (wide angle `>= 45°`)** | 493 | 38 | 1 | -0.8369% | `[-1.3701%, -0.2887%]` | 0.0056 | -1.1615% | -1.0454% | +0.2085% | 0.9141 |
| **G4 (leave-one-site-out)** | 2,192 | 5 | 2 | -0.1332% | `[-0.4760%, +0.0924%]` | 0.9403 | +0.4354% | -0.2961% | +0.1628% | 0.2411 |
| **Power check (`P1` + `0.10 * x_causal`)** | 2,192 | 54 | 2 | +1.0321% | `[-0.8845%, +2.9632%]` | 0.3173 | +0.5156% | -0.1237% | +1.1558% | 0.1240 |

- **Data integrity:** `days.csv` (LF-normalized) SHA-256 `9a61e5c85bd87e06…`, 96 `.csv.gz` tables manifest SHA-256 `bac440e42da7cd78…`.
- **Independent verification:** `check.py` (independent Cramer's rule solver, zero shared imports) matched `CHECK_PASS max_diff=8.840e-14`.

## Strongest limitation and next decisive test

- **Limitation:** One-minute seafloor bins smooth over sub-minute (< 30 s) foraging bursts or vocal reactions and do not separate silent whales.
- **Next decisive test:** Test close-range (<=2 km) click-pace following (sadeon-close-range-3d-pace-following) and pursue synchronized multi-tag/two-array datasets (issue #1062).

## Replay

```bash
D=$(mktemp -d)
python3 experiments/sadeon-close-range-3d-depth-following/score.py --self-test
python3 experiments/sadeon-close-range-3d-depth-following/score.py --json-out "$D/out.json"
python3 experiments/sadeon-close-range-3d-depth-following/check.py --json-in "$D/out.json"
```
