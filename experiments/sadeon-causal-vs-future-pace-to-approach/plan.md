# Pre-registered Plan: Cross-Channel Stage 4 Listener Test — Does a Neighbour's Click-Pace Speedup Predict Approach Steering?

## Research Question (Stage 4: Listener, Cross-Channel Acoustic Eavesdropping)

Across all 32 calibrated four-channel Atlantic seafloor deployments in `experiments/whale-minutes/` (`T-2986`, derived from `SADEON` + `S-AEON`), when two `paced` sperm whales `A` and `B` (`15° <= ang_diff(bearing_A(t), bearing_B(t)) <= 165°`) are simultaneously tracked across four consecutive minutes `(t-1, t, t+1, t+2)`, does Whale `A`'s prior click-pace shift `dA(t) = ln(iv_A(t) / iv_A(t-1))` (negative = clicking faster / foraging surge) predict Whale `B`'s next-minute angular approach velocity toward `A`'s minute-`t` bearing (`y = ang_diff(bearing_B(t), bearing_A(t)) - ang_diff(bearing_B(t+1), bearing_A(t))`) beyond `B`'s own prior approach velocity (`x_self = ang_diff(bearing_B(t-1), bearing_A(t)) - ang_diff(bearing_B(t), bearing_A(t))`) **and** strictly better than the unheard-future negative control `dA(t+2) = ln(iv_A(t+2) / iv_A(t+1))`?

## Closest Prior Result and Discriminating Observation

Closest prior results are `T-2444` (`theories/failed/faster-side.md`) and `T-3419` (`theories/failed/flank-pace.md`), which tested binary flank-side drift toward faster clicks on 304 cases from earlier uncalibrated tables, alongside `T-5687` (pace-to-pace) and `T-5691` (turn-to-turn) on `T-2986`. Sharing the recalibrated 8-site `T-2986` Atlantic seafloor encounters (`~15,000+` directed 4-minute quads), this test directly probes **cross-channel acoustic eavesdropping** (foraging click speedup -> physical approach steering) while holding `bearing_A(t)` fixed in `y` and `x_self` (eliminating kinematic leakage from `A`'s own motion), using handedness-invariant `ang_diff` (`15°–165°` to avoid `0°`/`180°` folds), and pairing `B`'s own prior approach velocity with an unheard-future control `dA(t+2)`.

## Data and Filtering (Frozen Before Scoring)

- **Input tables:** `experiments/whale-minutes/days.csv` (LF-normalized SHA-256) and all 96 `.csv.gz` files in `experiments/whale-minutes/{recordings,whales,minutes}/` (`T-2986`).
- **Track eligibility (`paced`):** Exact `T-2986` / `T-5695` criteria (`kind != "other"`, low-share `<15%` `pulses` downgrade, `fit >= 70.0`, `VAC` double-click exclusion, `0.5 <= uneven < 10.0`, `steady >= 60.0`).
- **Directed 4-minute quad `(A -> B, t)`:**
  - Same recording, `A != B`, both `paced`.
  - `A` has finite `bearing` at `t` and positive finite `interval` at `t-1, t, t+1, t+2`; `B` has finite `bearing` at `t-1, t, t+1`.
  - `15.0° <= ang_diff(bearing_A(t), bearing_B(t)) <= 165.0°`.
  - Variables:
    - `y = ang_diff(bearing_B(t), bearing_A(t)) - ang_diff(bearing_B(t+1), bearing_A(t))` (deg/min)
    - `x_self = ang_diff(bearing_B(t-1), bearing_A(t)) - ang_diff(bearing_B(t), bearing_A(t))` (deg/min)
    - `x_causal = ln(iv_A(t) / iv_A(t-1))`
    - `x_conc = ln(iv_A(t+1) / iv_A(t))` (diagnostic)
    - `x_future = ln(iv_A(t+2) / iv_A(t+1))` (negative control)

## Models, Inference, and Frozen Decision Criteria

- **Out-of-fold leave-one-cluster-out OLS:** `M0` (`y ~ 1 + x_self`), `M_causal`, `M_conc`, `M_future`.
- **Quad-weighted cluster SSE savings:** `S_causal(c) = SSE_0(c) - SSE_causal(c)` and `S_net(c) = SSE_future(c) - SSE_causal(c)`, tested by two-sided cluster sign-flip permutation (`N_PERM = 10,000`, `SplitMix64`, `SEED = 2027010207`) with 95% cluster-bootstrap CIs on pooled `%` gain (`N_BOOT = 5,000`).
- **Verdict = `SUPPORTED`** iff:
  1. **Primary `P1` (`(recorder, day)` clusters):** pooled causal gain `>= +0.50%`, 95% CI strictly `> 0`, `p_causal < 0.01`, AND net `causal - future` gain `> 0` with `p_net < 0.01`.
  2. **All four sensitivity checks (`G1`–`G4`)** (`G1`: confirmed `sperm` days; `G2`: distinct size `|pulses_A - pulses_B| >= 0.5 ms`; `G3`: mid-angle `45°–135°`; `G4`: leave-one-site-out) have pooled causal gain `> 0` and net `causal - future` gain `> 0`.
- Otherwise, **`NOT_SUPPORTED`**. Includes a built-in planted-signal power check (`y_planted = y - 1.5 * x_causal` — i.e., a `10%` pace speedup `x_causal = -0.10` causing `+0.15 deg/min` approach — standardized to `0.10 * SD(y)/SD(x_causal)` on real `P1` quads).
