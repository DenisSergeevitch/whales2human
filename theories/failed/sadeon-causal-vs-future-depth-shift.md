# T-5689 · Does a neighbour's 3D depth shift predict a sperm whale's next-minute depth shift?

**Verdict: `NOT_SUPPORTED`.** Across `4,424` directed 4-minute simultaneous 3D-depth quads (`57` `(recorder, day)` clusters across `5` calibrated Atlantic seafloor deployments in `experiments/whale-minutes/`, `T-2986`), Whale A's prior minute-to-minute vertical depth shift `dz_A(t)` **does not** improve out-of-fold prediction of Whale B's next-minute depth shift `dz_B(t+1)` beyond B's own prior vertical velocity `dz_B(t)` (`pooled causal MSE gain = -0.0545%`, cluster mean `delta_causal = -6.4537 m²`, two-sided sign-flip `p = 0.4862`), nor does it beat the unheard-future control `dz_A(t+2)` (`pooled future = -0.0617%`, `p = 0.8713`; net `causal - future = -7.8471 m²`, `p = 0.2780`).

Owner: @kviz781 · PR: [#5689](https://github.com/DenisSergeevitch/whales2human/pull/5689) · Date: 2027-01-02 · Frozen plan: [plan.md](../../experiments/sadeon-causal-vs-future-depth-shift/plan.md)

## Why this test matters

Earlier vertical depth-following tests (`T-1789` [depth-refresh.md](../current/depth-refresh.md) and `T-2035` [depth-yield.md](../current/depth-yield.md)) used 12 days of uncalibrated seafloor directions and turned inconclusive when `3 May 2020` or doubtful directions were excluded (`T-3162`, [studies.md](../../experiments/whale-minutes/studies.md)). Using the recalibrated `T-2986` Atlantic seafloor tables (`days.csv` + `recordings`/`whales`/`minutes` `.csv.gz`), this test pairs B's own prior vertical velocity `dz_B(t)` with an explicit **unheard-future negative control** `dz_A(t+2)` to separate acoustic following from shared prey-layer or dive-phase synchrony.

## Results (out-of-fold leave-one-cluster-out OLS)

| Slice | Quads | Clusters | Deployments | Pooled causal gain | Cluster `delta_causal` (`m²`) | `p_causal` | Pooled future gain | Cluster `delta_net` (`m²`) | `p_net` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **P1 (all paced, `angle >= 15°`)** | 4,424 | 57 | 5 | -0.0545% | -6.4537 | 0.4862 | -0.0617% | -7.8471 | 0.2780 |
| **G1 (confirmed `sperm` days)** | 3,364 | 45 | 3 | -0.0658% | -4.1474 | 0.5757 | -0.1584% | -1.0696 | 0.6811 |
| **G2 (distinct size `|dpulses| >= 0.5 ms`)** | 330 | 26 | 2 | -0.1922% | +63.6610 | 0.3861 | -2.0526% | +88.5189 | 0.2139 |
| **G3 (wide angle `>= 45°`)** | 2,124 | 43 | 5 | -0.2228% | -3.7473 | 0.0002 | -0.1115% | -8.1032 | 0.2897 |
| **G4 (leave-one-deployment-out)** | 4,424 | 5 | 5 | -0.1685% | -13.4976 | 0.5682 | -0.0740% | -1.1830 | 0.7495 |

- **Concurrent diagnostic (`P1`, `dz_A(t+1)`):** pooled gain `+0.7112%`, cluster mean `+28.3945 m²` (`p = 0.3164`).
- **Data integrity:** `days.csv` SHA-256 `9f1f97a08cf1c7fa…`, 96 `.csv.gz` tables manifest SHA-256 `bac440e42da7cd78…`.
- **Independent verification:** `check.py` (independent 2×2 / 3×3 Cramer's rule solver, zero shared imports with `score.py`) reproduced every count, gain, and permutation p-value (`CHECK_PASS max_diff=2.411e-12`).

## Strongest limitation and next decisive test

- **Limitation:** One-minute averaged depths from single four-hydrophone seafloor landers average out sub-minute dive-onset or foraging-chase maneuvers and only yield 3D depth where surface-reflected echo paths are cleanly resolved (here 5 deployments at Blake Escarpment and Savannah).
- **Next decisive test:** Test horizontal bearing-turn following across all 9 calibrated Atlantic sites (where bearing does not require surface-echo 3D depth resolution) and test discrete acoustic events (male slow-click onsets, buzzes, or pauses) as triggers of next-minute turning or depth shifts.

## Replay

```bash
D=$(mktemp -d)
python3 experiments/sadeon-causal-vs-future-depth-shift/score.py --self-test
python3 experiments/sadeon-causal-vs-future-depth-shift/score.py --json-out "$D/out.json"
python3 experiments/sadeon-causal-vs-future-depth-shift/check.py --json-in "$D/out.json"
```
