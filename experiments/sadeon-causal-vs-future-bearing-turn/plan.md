# Pre-registered Plan: Causal vs. Unheard-Future Horizontal Bearing-Turn Prediction Across 9 Atlantic Seafloor Sites

## Research Question (Stage 4: Listener)

Across all 32 calibrated four-channel Atlantic seafloor deployments spanning 9 sites in `experiments/whale-minutes/` (`T-2986`, derived from `SADEON` + `S-AEON`), when two `paced` sperm whales `A` and `B` separated by at least `15°` in bearing are tracked across four consecutive minutes `(t-1, t, t+1, t+2)`, does Whale `A`'s prior minute-to-minute signed bearing turn `dtheta_A(t) = wrap(bearing_A(t) - bearing_A(t-1))` predict Whale `B`'s next-minute signed bearing turn `dtheta_B(t+1) = wrap(bearing_B(t+1) - bearing_B(t))` beyond `B`'s own prior turn `dtheta_B(t)` **and** strictly better than the unheard-future negative control `dtheta_A(t+2) = wrap(bearing_A(t+2) - bearing_A(t+1))`?

## Closest Prior Result and Discriminating Observation

Closest prior results are `T-2229` (`theories/current/unseen-turns.md`, which tested turning synchrony almost entirely at one site) and `T-1731` (`discoveries/shared-course-leverage.md`, which measured shared whole-track course and lost support when doubtful directions were excluded in `T-3162`), alongside `T-5687` (click-pace shift) and `T-5689` (3D depth shift) on the same `T-2986` encounters. Sharing the recalibrated `T-2986` Atlantic seafloor encounters across all 9 sites, this test distinguishes causal acoustic turn-following from shared ocean currents, bathymetric steering, or group drift by pairing `B`'s own prior bearing turn `dtheta_B(t)` with an explicit unheard-future control `dtheta_A(t+2)`: causal turn-following requires `dtheta_A(t)` to reduce out-of-fold squared error both relative to `B`'s own prior turn (`delta_causal > 0`) and strictly more than `dtheta_A(t+2)` (`delta_net = delta_causal - delta_future > 0`), whereas shared current/bathymetry drift is time-symmetric (`delta_causal <= delta_future`). Note that because `A` and `B` share the same seafloor recorder, any recorder-level bearing handedness reversal (`#3158`) flips both `dtheta_A` and `dtheta_B` simultaneously, leaving their signed covariance and OLS slope invariant.

## Data and Filtering (Frozen Before Scoring)

- **Input tables:** `experiments/whale-minutes/days.csv` and all 96 `.csv.gz` files in `experiments/whale-minutes/{recordings,whales,minutes}/` (`T-2986`).
- **Track eligibility (`paced`):** Exact `T-2986` / `T-5687` / `T-5689` criteria:
  - Exclude `days.csv` days with `kind == "other"`, and downgrade `kind == "sperm"` days where `< 15%` of non-double-click tracks have `pulses`.
  - Exclude recordings with `fit < 70.0` (or missing `fit`).
  - Exclude `VAC2018-510` / `VAC2019-510` double-click tracks (`interval >= 1.4` and `low >= 0.9`).
  - Require `0.5 <= uneven < 10.0` and `steady >= 60.0`.
- **Directed 4-minute quad `(A -> B, t)`:**
  - Same recording, `A != B`, both `paced`.
  - Both `A` and `B` have finite `bearing` at minutes `t-1, t, t+1`, and `A` also has finite `bearing` at minute `t+2`.
  - Angular separation at minute `t`: `ang_diff(bearing_A(t), bearing_B(t)) >= 15.0°`.
  - Signed shortest-arc wrap function `wrap(d) = (d + 180.0) % 360.0 - 180.0` (in degrees per minute):
    - `y = dtheta_B(t+1) = wrap(bearing_B(t+1) - bearing_B(t))`
    - `x_self = dtheta_B(t) = wrap(bearing_B(t) - bearing_B(t-1))`
    - `x_causal = dtheta_A(t) = wrap(bearing_A(t) - bearing_A(t-1))`
    - `x_conc = dtheta_A(t+1) = wrap(bearing_A(t+1) - bearing_A(t))` (diagnostic only)
    - `x_future = dtheta_A(t+2) = wrap(bearing_A(t+2) - bearing_A(t+1))` (negative control)

## Models and Out-of-Fold Evaluation

- **Clustering unit:** `(recorder, day)` cluster (`P1`, `G1`–`G3`) and `site` cluster (`G4`, leave-one-site-out across all 9 Atlantic sites).
- **Out-of-fold leave-one-cluster-out OLS:**
  - `M0` (own-turn baseline): `y ~ 1 + x_self`
  - `M_causal`: `y ~ 1 + x_self + x_causal`
  - `M_conc`: `y ~ 1 + x_self + x_conc`
  - `M_future`: `y ~ 1 + x_self + x_future`
- **Inference:** Two-sided cluster sign-flip permutation test (`N_PERM = 10,000`, deterministic `SplitMix64`, `SEED = 2027010203`) and cluster percentile bootstrap 95% CI (`N_BOOT = 5,000`).

## Frozen Decision Criteria

The hypothesis is **SUPPORTED** if and only if **all** of the following hold:

1. **Primary test `P1` (all eligible `paced` bearing quads, `angle >= 15°`):**
   - `mean(d_causal) > 0` with two-sided sign-flip `p_causal < 0.01`,
   - Pooled out-of-fold MSE reduction `>= +0.5%`,
   - `mean(d_net) > 0` with two-sided sign-flip `p_net < 0.01` (causal strictly beats unheard future).
2. **All four sensitivity checks (`G1`–`G4`) have `mean(d_causal) > 0` and `mean(d_net) > 0`:**
   - `G1`: Confirmed sperm-whale days only (`kind == "sperm"` after low-share check).
   - `G2`: Distinct-size pairs (`|pulses_A - pulses_B| >= 0.5 ms`).
   - `G3`: Wide angular separation (`ang_diff >= 45.0°`).
   - `G4`: Leave-one-site-out across all Atlantic sites (`site` cluster).

Otherwise, the verdict is **NOT_SUPPORTED**.
