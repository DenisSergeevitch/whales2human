# Pre-registered Plan: Close-Range (<= 2 km) 3D Click-Pace Shift Following with Quad-Weighted Cluster Power

## Research Question (Stage 4: Listener, Close-Range 3D Acoustic Coordination)

Across the calibrated `T-2986` Atlantic seafloor deployments with 3D `(bearing, range, depth)` tracks (`experiments/whale-minutes/`, derived from `SADEON` + `S-AEON`), restricting strictly to **physically nearby companions within 2,000 m 3D Euclidean distance** (`50 m <= dist3d(A(t), B(t)) <= 2000 m`, `angle >= 15°`), does Whale `A`'s prior minute-to-minute click-pace shift `dA(t) = ln(iv_A(t) / iv_A(t-1))` predict Whale `B`'s next-minute pace shift `dB(t+1) = ln(iv_B(t+1) / iv_B(t))` beyond `B`'s own prior pace shift `dB(t)` **and** strictly better than the unheard-future negative control `dA(t+2)`?

## Closest Prior Result and Discriminating Observation

Closest prior result is `T-5687` (`theories/failed/sadeon-causal-vs-future-pace-shift.md`), which pooled all 8 Atlantic sites regardless of inter-whale 3D distance (mixing nearby companions with distant whales >10 km apart) and used unweighted cluster-mean MSE. Alongside `T-5717` (close-range 3D Euclidean approach velocity) and `T-5719` (close-range `<= 2 km` 3D depth following), this test restricts strictly to nearby 3D companions (`<= 2 km`, and `<= 1 km` in `G3`) and uses **quad-weighted cluster SSE savings** + cluster-bootstrapped pooled `%` MSE gain with a built-in `slope = +0.10` planted-signal power check.

## Data and Filtering (Frozen Before Scoring)

- **Input tables:** `experiments/whale-minutes/days.csv` (LF-normalized SHA-256) and all 96 `.csv.gz` files in `experiments/whale-minutes/{recordings,whales,minutes}/` (`T-2986`).
- **Track eligibility (`paced`):** Exact `T-2986` / `T-5719` criteria (`kind != "other"`, low-share `<15%` `pulses` downgrade, `fit >= 70.0`, `VAC` double-click exclusion, `0.5 <= uneven < 10.0`, `steady >= 60.0`).
- **Directed 4-minute close-range 3D quad `(A -> B, t)`:**
  - Same recording, `A != B`, both `paced`.
  - Both `A` and `B` have finite `(bearing, range, depth)` at `t`, and positive finite `interval` at `t-1, t, t+1`; `A` also has positive finite `interval` at `t+2`.
  - `round(ang_diff(bearing_A(t), bearing_B(t)), 9) >= 15.0°` and `50.0 <= round(dist3d(A(t), B(t)), 6) <= 2000.0 m`.
  - Variables:
    - `y = ln(iv_B(t+1) / iv_B(t))`
    - `x_self = ln(iv_B(t) / iv_B(t-1))`
    - `x_causal = ln(iv_A(t) / iv_A(t-1))`
    - `x_conc = ln(iv_A(t+1) / iv_A(t))` (diagnostic)
    - `x_future = ln(iv_A(t+2) / iv_A(t+1))` (negative control)

## Models, Inference, and Frozen Decision Criteria

- **Out-of-fold leave-one-cluster-out OLS:** `M0` (`y ~ 1 + x_self`), `M_causal`, `M_conc`, `M_future`.
- **Quad-weighted cluster SSE savings:** `S_causal(c) = SSE_0(c) - SSE_causal(c)` and `S_net(c) = SSE_future(c) - SSE_causal(c)`, tested by two-sided cluster sign-flip permutation (`N_PERM = 10,000`, `SplitMix64`, `SEED = 2027010217`) with 95% cluster-bootstrap CIs on pooled `%` gain (`N_BOOT = 5,000`).
- **Verdict = `SUPPORTED`** iff:
  1. **Primary `P1` (`dist3d <= 2000 m`, `(recorder, day)` clusters):** pooled causal gain `>= +0.50%`, 95% CI strictly `> 0`, `p_causal < 0.01`, AND net `causal - future` gain `> 0` with `p_net < 0.01`.
  2. **All four sensitivity checks (`G1`–`G4`)** (`G1`: confirmed `sperm` days; `G2`: distinct size `|pulses_A - pulses_B| >= 0.5 ms`; `G3`: ultra-close `dist3d <= 1000 m`; `G4`: leave-one-deployment-out across `recorder` clusters) have pooled causal gain `> 0` and net `causal - future` gain `> 0`.
- Otherwise, **`NOT_SUPPORTED`**. Includes a built-in planted-signal power check (`y_planted = y + 0.10 * x_causal`).
