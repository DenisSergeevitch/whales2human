# Pre-registered Plan: Nonlinear Threshold Stage 4 Listener Test — Do Abrupt Neighbour Click-Pace Speedups (>=14%) Trigger Approach Steering?

## Research Question (Stage 4: Listener, Nonlinear Threshold Acoustic Eavesdropping)

Across all 32 calibrated four-channel Atlantic seafloor deployments spanning 8 sites in `experiments/whale-minutes/` (`T-2986`, derived from `SADEON` + `S-AEON`), when two `paced` sperm whales `A` and `B` (`15° <= ang_diff(bearing_A(t), bearing_B(t)) <= 165°`) are simultaneously tracked across four consecutive minutes `(t-1, t, t+1, t+2)`, does an **abrupt, large click-pace speedup** by Whale `A` (`I_causal = 1` if `ln(iv_A(t) / iv_A(t-1)) <= -0.15`, i.e., `>= 14%` faster clicking in one minute, `0` otherwise) predict Whale `B`'s next-minute angular approach velocity toward `A`'s fixed minute-`t` bearing (`y = ang_diff(bearing_B(t), bearing_A(t)) - ang_diff(bearing_B(t+1), bearing_A(t))`) beyond `B`'s own prior approach velocity `x_self` **and** strictly better than the unheard-future threshold control `I_future = 1[ln(iv_A(t+2) / iv_A(t+1)) <= -0.15]`?

## Closest Prior Result and Discriminating Observation

Closest prior result is `T-5698` (`theories/failed/sadeon-causal-vs-future-pace-to-approach.md`), which tested a continuous **linear** slope across all routine minute-to-minute pace jitters on the same `T-2986` encounters. A biological listener might ignore small routine pace noise and only steer toward a neighbor when it hears a **large, abrupt foraging speedup** (`<= -0.15` log-interval drop, `~14%+` faster clicking). Replacing the linear predictor with a frozen binary threshold indicator `I_causal` paired with the unheard-future threshold control `I_future` directly tests this nonlinear threshold eavesdropping hypothesis while eliminating linear-model dilution from routine pace fluctuations.

## Data and Filtering (Frozen Before Scoring)

- **Input tables:** `experiments/whale-minutes/days.csv` (LF-normalized SHA-256) and all 96 `.csv.gz` files in `experiments/whale-minutes/{recordings,whales,minutes}/` (`T-2986`).
- **Track eligibility (`paced`):** Exact `T-2986` / `T-5698` criteria (`kind != "other"`, low-share `<15%` `pulses` downgrade, `fit >= 70.0`, `VAC` double-click exclusion, `0.5 <= uneven < 10.0`, `steady >= 60.0`).
- **Directed 4-minute quad `(A -> B, t)`:**
  - Same recording, `A != B`, both `paced`.
  - `A` has finite `bearing` at `t` and positive finite `interval` at `t-1, t, t+1, t+2`; `B` has finite `bearing` at `t-1, t, t+1`.
  - `15.0° <= round(ang_diff(bearing_A(t), bearing_B(t)), 9) <= 165.0°`.
  - Variables:
    - `y = ang_diff(bearing_B(t), bearing_A(t)) - ang_diff(bearing_B(t+1), bearing_A(t))` (deg/min)
    - `x_self = ang_diff(bearing_B(t-1), bearing_A(t)) - ang_diff(bearing_B(t), bearing_A(t))` (deg/min)
    - `x_causal = 1.0 if ln(iv_A(t) / iv_A(t-1)) <= -0.15 else 0.0`
    - `x_conc = 1.0 if ln(iv_A(t+1) / iv_A(t)) <= -0.15 else 0.0` (diagnostic)
    - `x_future = 1.0 if ln(iv_A(t+2) / iv_A(t+1)) <= -0.15 else 0.0` (negative control)

## Models, Inference, and Frozen Decision Criteria

- **Out-of-fold leave-one-cluster-out OLS:** `M0` (`y ~ 1 + x_self`), `M_causal`, `M_conc`, `M_future`.
- **Quad-weighted cluster SSE savings:** `S_causal(c) = SSE_0(c) - SSE_causal(c)` and `S_net(c) = SSE_future(c) - SSE_causal(c)`, tested by two-sided cluster sign-flip permutation (`N_PERM = 10,000`, `SplitMix64`, `SEED = 2027010213`) with 95% cluster-bootstrap CIs on pooled `%` gain (`N_BOOT = 5,000`).
- **Verdict = `SUPPORTED`** iff:
  1. **Primary `P1` (`(recorder, day)` clusters):** pooled causal gain `>= +0.50%`, 95% CI strictly `> 0`, `p_causal < 0.01`, AND net `causal - future` gain `> 0` with `p_net < 0.01`.
  2. **All four sensitivity checks (`G1`–`G4`)** (`G1`: confirmed `sperm` days; `G2`: distinct size `|pulses_A - pulses_B| >= 0.5 ms`; `G3`: mid-angle `45°–135°`; `G4`: leave-one-site-out) have pooled causal gain `> 0` and net `causal - future` gain `> 0`.
- Otherwise, **`NOT_SUPPORTED`**. Includes a built-in planted-signal power check (`y_planted = y + 0.50 * x_causal`, i.e., a `+0.50 deg/min` approach shift after an extreme speedup).
