# Pre-registered Plan: Causal vs. Unheard-Future Received Loudness (Beam/Range) Shift Prediction Across Atlantic Seafloor Sites

## Research Question (Stage 4: Listener)

Across all 32 calibrated four-channel Atlantic seafloor deployments in `experiments/whale-minutes/` (`T-2986`, derived from `SADEON` + `S-AEON`), when two `paced` sperm whales `A` and `B` separated by at least `15°` in bearing are simultaneously tracked across four consecutive minutes `(t-1, t, t+1, t+2)`, does Whale `A`'s prior minute-to-minute received click loudness shift `dloud_A(t) = loud_A(t) - loud_A(t-1)` (in dB, capturing directional acoustic beam turns and radial approach/recession) predict Whale `B`'s next-minute loudness shift `dloud_B(t+1) = loud_B(t+1) - loud_B(t)` beyond `B`'s own prior shift `dloud_B(t)` **and** strictly better than the unheard-future negative control `dloud_A(t+2) = loud_A(t+2) - loud_A(t+1)`?

## Closest Prior Result and Discriminating Observation

Closest prior results are `T-5687` (click-pace shift), `T-5689` (3D vertical depth shift), `T-5691` (horizontal bearing turn), and `T-5695` (click-activity shift) on the same `T-2986` Atlantic seafloor encounters. Because sperm whale biosonar clicks have a narrow (~10°) directional beam, received loudness (`loud`, dB) on a seafloor lander is sensitive to head/body orientation sweeps and radial range changes that bearing azimuth alone cannot resolve. Pairing `B`'s own prior shift `dloud_B(t)` with an explicit unheard-future control `dloud_A(t+2)` separates causal acoustic orientation/approach following (`delta_causal > 0` and `delta_causal > delta_future`) from time-symmetric ambient noise fluctuations, propagation changes, or synchronized group transit past the lander (`delta_causal <= delta_future`).

## Data and Filtering (Frozen Before Scoring)

- **Input tables:** `experiments/whale-minutes/days.csv` (LF-normalized SHA-256) and all 96 `.csv.gz` files in `experiments/whale-minutes/{recordings,whales,minutes}/` (`T-2986`).
- **Track eligibility (`paced`):** Exact `T-2986` / `T-5695` criteria:
  - Exclude `days.csv` days with `kind == "other"`, and downgrade `kind == "sperm"` days where `< 15%` of non-double-click tracks have `pulses`.
  - Exclude recordings with `fit < 70.0` (or missing `fit`).
  - Exclude `VAC2018-510` / `VAC2019-510` double-click tracks (`interval >= 1.4` and `low >= 0.9`).
  - Require `0.5 <= uneven < 10.0` and `steady >= 60.0`.
- **Directed 4-minute quad `(A -> B, t)`:**
  - Same recording, `A != B`, both `paced`.
  - Both `A` and `B` have finite `bearing` and finite `loud` at minutes `t-1, t, t+1`, and `A` also has finite `loud` at minute `t+2`.
  - Angular separation at minute `t`: `ang_diff(bearing_A(t), bearing_B(t)) >= 15.0°`.
  - Variables (dB/min):
    - `y = loud_B(t+1) - loud_B(t)`
    - `x_self = loud_B(t) - loud_B(t-1)`
    - `x_causal = loud_A(t) - loud_A(t-1)`
    - `x_conc = loud_A(t+1) - loud_A(t)` (diagnostic only)
    - `x_future = loud_A(t+2) - loud_A(t+1)` (negative control)

## Models, Inference, and Frozen Decision Criteria

- **Out-of-fold leave-one-cluster-out OLS:** `M0` (`y ~ 1 + x_self`), `M_causal`, `M_conc`, `M_future`.
- **Quad-weighted cluster statistic:** Cluster-total SSE savings `S_causal(c) = SSE_0(c) - SSE_causal(c)` and `S_net(c) = SSE_future(c) - SSE_causal(c)`, tested by two-sided cluster sign-flip permutation (`N_PERM = 10,000`, `SplitMix64`, `SEED = 2027010206`) with 95% cluster-bootstrap CIs on pooled `%` gain (`N_BOOT = 5,000`).
- **Verdict = `SUPPORTED`** iff:
  1. **Primary `P1` (`angle >= 15°`, `(recorder, day)` clusters):** pooled causal gain `>= +0.50%`, 95% CI strictly `> 0`, `p_causal < 0.01`, AND net `causal - future` gain `> 0` with `p_net < 0.01`.
  2. **All four sensitivity checks (`G1`–`G4`)** (`G1`: confirmed `sperm` days; `G2`: distinct size `|pulses_A - pulses_B| >= 0.5 ms`; `G3`: wide angle `>= 45°`; `G4`: leave-one-site-out) have pooled causal gain `> 0` and net `causal - future` gain `> 0`.
- Otherwise, **`NOT_SUPPORTED`**. Includes a built-in planted-signal power check (`y_planted = y + 0.10 * x_causal` on real `P1` quads).
