# Pre-registered Plan: Close-Range 3D Euclidean Stage 4 Listener Test — Does a Neighbour's Click-Pace Speedup Cause Physical 3D Approach?

## Research Question (Stage 4: Listener, Close-Range 3D Euclidean Eavesdropping)

Across the calibrated `T-2986` Atlantic seafloor deployments with 3D `(bearing, range, depth)` tracks (`experiments/whale-minutes/`, derived from `SADEON` + `S-AEON`), when two `paced` sperm whales `A` and `B` are within **3,000 m 3D Euclidean distance** (`dist3d(A(t), B(t)) <= 3000 m`, `angle >= 15°`) across four consecutive minutes `(t-1, t, t+1, t+2)`, does Whale `A`'s prior click-pace shift `dA(t) = ln(iv_A(t) / iv_A(t-1))` (negative = clicking faster / foraging surge) predict Whale `B`'s next-minute **3D Euclidean closing velocity** toward `A`'s fixed minute-`t` 3D position (`y = dist3d(B(t), A(t)) - dist3d(B(t+1), A(t))` in metres/min) beyond `B`'s own prior 3D closing velocity (`x_self = dist3d(B(t-1), A(t)) - dist3d(B(t), A(t))`) **and** strictly better than the unheard-future negative control `dA(t+2)`?

## Closest Prior Result and Discriminating Observation

Closest prior results are `T-5698` (`theories/failed/sadeon-causal-vs-future-pace-to-approach.md`, which used 2D azimuth bearing only and pooled pairs at unknown distances up to >10 km) and `T-5712` (`theories/failed/sadeon-causal-vs-future-pace-to-elevation.md`, vertical elevation only) on the same `T-2986` archive. A key biological objection to bearing-only tests is that true eavesdropping may occur only among **physically nearby companions (`<= 3 km`, and `<= 2 km` in `G3`)** and may involve radial range closure invisible to azimuth alone. Computing true 3D Euclidean coordinates `(range*sin(bearing), range*cos(bearing), depth)` (100% invariant to recorder azimuth rotation and handedness `#3158`), holding `A(t)` fixed in `y` and `x_self` (zero kinematic leakage from `A`'s motion), and pairing `B`'s own prior 3D closing speed with unheard-future `dA(t+2)` directly tests physical 3D approach after a neighbor's foraging speedup.

## Data and Filtering (Frozen Before Scoring)

- **Input tables:** `experiments/whale-minutes/days.csv` (LF-normalized SHA-256) and all 96 `.csv.gz` files in `experiments/whale-minutes/{recordings,whales,minutes}/` (`T-2986`).
- **Track eligibility (`paced`):** Exact `T-2986` / `T-5698` criteria (`kind != "other"`, low-share `<15%` `pulses` downgrade, `fit >= 70.0`, `VAC` double-click exclusion, `0.5 <= uneven < 10.0`, `steady >= 60.0`).
- **Directed 4-minute 3D quad `(A -> B, t)`:**
  - Same recording, `A != B`, both `paced`.
  - `A` has finite `(bearing, range, depth)` at `t` and positive finite `interval` at `t-1, t, t+1, t+2`; `B` has finite `(bearing, range, depth)` at `t-1, t, t+1`.
  - `round(ang_diff(bearing_A(t), bearing_B(t)), 9) >= 15.0°` and `dist3d(A(t), B(t)) <= 3000.0 m` (and `>= 50.0 m` to prevent same-track splitting).
  - Variables:
    - `y = dist3d(B(t), A(t)) - dist3d(B(t+1), A(t))` (m/min closing toward A's 3D position)
    - `x_self = dist3d(B(t-1), A(t)) - dist3d(B(t), A(t))` (m/min)
    - `x_causal = ln(iv_A(t) / iv_A(t-1))`
    - `x_conc = ln(iv_A(t+1) / iv_A(t))` (diagnostic)
    - `x_future = ln(iv_A(t+2) / iv_A(t+1))` (negative control)

## Models, Inference, and Frozen Decision Criteria

- **Out-of-fold leave-one-cluster-out OLS:** `M0` (`y ~ 1 + x_self`), `M_causal`, `M_conc`, `M_future`.
- **Quad-weighted cluster SSE savings:** `S_causal(c) = SSE_0(c) - SSE_causal(c)` and `S_net(c) = SSE_future(c) - SSE_causal(c)`, tested by two-sided cluster sign-flip permutation (`N_PERM = 10,000`, `SplitMix64`, `SEED = 2027010215`) with 95% cluster-bootstrap CIs on pooled `%` gain (`N_BOOT = 5,000`).
- **Verdict = `SUPPORTED`** iff:
  1. **Primary `P1` (`dist3d <= 3000 m`, `(recorder, day)` clusters):** pooled causal gain `>= +0.50%`, 95% CI strictly `> 0`, `p_causal < 0.01`, AND net `causal - future` gain `> 0` with `p_net < 0.01`.
  2. **All four sensitivity checks (`G1`–`G4`)** (`G1`: confirmed `sperm` days; `G2`: distinct size `|pulses_A - pulses_B| >= 0.5 ms`; `G3`: very close 3D range `dist3d <= 2000 m`; `G4`: leave-one-deployment-out across `recorder` clusters) have pooled causal gain `> 0` and net `causal - future` gain `> 0`.
- Otherwise, **`NOT_SUPPORTED`**. Includes a built-in standardized `-0.10 SD` planted-signal power check (`y_planted = y - 0.10 * (SD(y)/SD(x_causal)) * x_causal`).
