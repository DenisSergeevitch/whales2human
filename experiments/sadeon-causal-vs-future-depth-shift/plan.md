# Pre-registered Plan: Causal vs. Unheard-Future 3D Depth-Shift Prediction in Atlantic Seafloor Sperm Whales

## Research Question (Stage 4: Listener)

Across the 32 calibrated four-channel Atlantic seafloor deployments in `experiments/whale-minutes/` (`T-2986`, derived from `SADEON` + `S-AEON`), when two `paced` sperm whales `A` and `B` separated by at least `15°` in bearing both have measured 3D `depth` across four consecutive minutes `(t-1, t, t+1, t+2)`, does Whale `A`'s prior minute-to-minute vertical depth shift `dz_A(t) = depth_A(t) - depth_A(t-1)` predict Whale `B`'s next-minute vertical depth shift `dz_B(t+1) = depth_B(t+1) - depth_B(t)` beyond `B`'s own prior vertical velocity `dz_B(t)` **and** strictly better than the unheard-future negative control `dz_A(t+2) = depth_A(t+2) - depth_A(t+1)`?

## Closest Prior Result and Discriminating Observation

Closest prior results are `T-1789` (`theories/current/depth-refresh.md`) and `T-2035` (`theories/current/depth-yield.md`), which tested vertical depth following on earlier uncalibrated Blake Escarpment / Savannah tables across 12 days and turned inconclusive when `3 May 2020` or doubtful directions were removed (`T-3162`, `experiments/whale-minutes/studies.md`), alongside `T-5687` (`theories/failed/sadeon-causal-vs-future-pace-shift.md`) which tested click-pace shifts on the same `T-2986` encounters. Sharing the recalibrated `T-2986` Atlantic seafloor encounters (`days.csv` + `recordings`/`whales`/`minutes` `.csv.gz`), this test distinguishes acoustic listener following from shared vertical prey-layer / dive-phase synchrony by pairing `B`'s own prior vertical velocity `dz_B(t)` with an explicit unheard-future control `dz_A(t+2)`: causal acoustic following requires `dz_A(t)` to reduce out-of-fold squared error both relative to `B`'s own velocity (`delta_causal > 0`) and strictly more than `dz_A(t+2)` (`delta_net = delta_causal - delta_future > 0`), whereas shared environment or synchronized dive profiles predict time-symmetric or null `delta_net`.

## Data and Filtering (Frozen Before Scoring)

- **Input tables:** `experiments/whale-minutes/days.csv` and all 96 `.csv.gz` files in `experiments/whale-minutes/{recordings,whales,minutes}/` (`T-2986`).
- **Track eligibility (`paced`):** Matching `T-2986` / `T-5687` criteria:
  - Exclude `days.csv` days with `kind == "other"`, and downgrade `kind == "sperm"` days where `< 15%` of non-double-click tracks have `pulses`.
  - Exclude recordings with `fit < 70.0` (or missing `fit`).
  - Exclude `VAC2018-510` / `VAC2019-510` double-click tracks (`interval >= 1.4` and `low >= 0.9`).
  - Require `0.5 <= uneven < 10.0` and `steady >= 60.0`.
- **Directed 4-minute quad `(A -> B, t)`:**
  - Same recording, `A != B`, both `paced`.
  - Both `A` and `B` have finite `bearing` and finite `depth` at minutes `t-1, t, t+1`, and `A` also has finite `depth` at minute `t+2`.
  - Angular separation at minute `t`: `ang_diff(bearing_A(t), bearing_B(t)) >= 15.0°`.
  - Variables (in metres per minute):
    - `y = dz_B(t+1) = depth_B(t+1) - depth_B(t)`
    - `x_self = dz_B(t) = depth_B(t) - depth_B(t-1)`
    - `x_causal = dz_A(t) = depth_A(t) - depth_A(t-1)`
    - `x_conc = dz_A(t+1) = depth_A(t+1) - depth_A(t)` (diagnostic only)
    - `x_future = dz_A(t+2) = depth_A(t+2) - depth_A(t+1)` (negative control)

## Models and Out-of-Fold Evaluation

- **Clustering unit:** `(recorder, day)` cluster (all recordings on one deployment on one UTC date).
- **Out-of-fold leave-one-cluster-out OLS:**
  - `M0` (own-velocity baseline): `y ~ 1 + x_self`
  - `M_causal`: `y ~ 1 + x_self + x_causal`
  - `M_conc`: `y ~ 1 + x_self + x_conc`
  - `M_future`: `y ~ 1 + x_self + x_future`
- **Cluster-level statistics:** For each cluster `c`, compute cluster mean squared errors `MSE_0(c)`, `MSE_causal(c)`, `MSE_conc(c)`, `MSE_future(c)`, and paired gains `d_causal(c) = MSE_0(c) - MSE_causal(c)`, `d_future(c) = MSE_0(c) - MSE_future(c)`, and `d_net(c) = d_causal(c) - d_future(c) = MSE_future(c) - MSE_causal(c)`.
- **Inference:** Two-sided cluster sign-flip permutation test (`N_PERM = 10,000`, deterministic `SplitMix64`, `SEED = 2027010202`) and cluster percentile bootstrap 95% CI (`N_BOOT = 5,000`).

## Frozen Decision Criteria

The hypothesis is **SUPPORTED** if and only if **all** of the following hold:

1. **Primary test `P1` (all eligible `paced` 3D-depth quads, `angle >= 15°`):**
   - `mean(d_causal) > 0` with two-sided sign-flip `p_causal < 0.01`,
   - Pooled out-of-fold MSE reduction `>= +0.5%`,
   - `mean(d_net) > 0` with two-sided sign-flip `p_net < 0.01` (causal strictly beats unheard future).
2. **All four sensitivity checks (`G1`–`G4`) have `mean(d_causal) > 0` and `mean(d_net) > 0`:**
   - `G1`: Confirmed sperm-whale days only (`kind == "sperm"` after low-share check).
   - `G2`: Distinct-size pairs (`|pulses_A - pulses_B| >= 0.5 ms`, ruling out single-whale multipath splitting).
   - `G3`: Wide angular separation (`ang_diff >= 45.0°`).
   - `G4`: Leave-one-deployment-out (`recorder` cluster instead of `(recorder, day)` cluster) across all deployments with eligible 3D-depth quads.

Otherwise, the verdict is **NOT_SUPPORTED**.
