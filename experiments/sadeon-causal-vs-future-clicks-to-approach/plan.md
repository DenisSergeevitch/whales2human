# Pre-registered Plan: Cross-Channel Stage 4 Listener Test — Does a Neighbour's Click-Activity Surge or Drop Predict Approach Steering?

## Research Question (Stage 4: Listener, Cross-Channel Acoustic Eavesdropping)

Across all 32 calibrated four-channel Atlantic seafloor deployments spanning 8 sites in `experiments/whale-minutes/` (`T-2986`, derived from `SADEON` + `S-AEON`), when two `paced` sperm whales `A` and `B` (`15° <= ang_diff(bearing_A(t), bearing_B(t)) <= 165°`) are simultaneously tracked across four consecutive minutes `(t-1, t, t+1, t+2)`, does Whale `A`'s prior minute-to-minute log click-activity shift `dC_A(t) = ln((clicks_A(t) + 1) / (clicks_A(t-1) + 1))` (capturing foraging click surges, partial-minute pauses, or buzz-associated rate shifts) predict Whale `B`'s next-minute angular approach velocity toward `A`'s fixed minute-`t` bearing (`y = ang_diff(bearing_B(t), bearing_A(t)) - ang_diff(bearing_B(t+1), bearing_A(t))`) beyond `B`'s own prior approach velocity (`x_self = ang_diff(bearing_B(t-1), bearing_A(t)) - ang_diff(bearing_B(t), bearing_A(t))`) **and** strictly better than the unheard-future negative control `dC_A(t+2)`?

## Closest Prior Result and Discriminating Observation

Closest prior results are `T-5698` (`theories/failed/sadeon-causal-vs-future-pace-to-approach.md`, which tested steady inter-click interval `ln(interval)` as the cue) and `T-5695` (`theories/failed/sadeon-causal-vs-future-click-activity.md`, which tested click-activity to click-activity coupling) on the same `T-2986` encounters. Unlike steady `interval`, minute-level `clicks` detects brief foraging pauses and rapid click bursts even when steady search spacing is unchanged. Holding `bearing_A(t)` fixed removes kinematic leakage from `A`'s own motion, `ang_diff` is invariant to recorder handedness (`#3158`), and pairing `B`'s own prior approach velocity with unheard-future `dC_A(t+2)` separates causal acoustic eavesdropping from shared geometry or group drift.

## Data and Filtering (Frozen Before Scoring)

- **Input tables:** `experiments/whale-minutes/days.csv` (LF-normalized SHA-256) and all 96 `.csv.gz` files in `experiments/whale-minutes/{recordings,whales,minutes}/` (`T-2986`).
- **Track eligibility (`paced`):** Exact `T-2986` / `T-5695` criteria (`kind != "other"`, low-share `<15%` `pulses` downgrade, `fit >= 70.0`, `VAC` double-click exclusion, `0.5 <= uneven < 10.0`, `steady >= 60.0`).
- **Directed 4-minute quad `(A -> B, t)`:**
  - Same recording, `A != B`, both `paced`.
  - `A` has finite `bearing` at `t` and non-negative `clicks` at `t-1, t, t+1, t+2`; `B` has finite `bearing` at `t-1, t, t+1`.
  - `15.0° <= round(ang_diff(bearing_A(t), bearing_B(t)), 9) <= 165.0°`.
  - Variables:
    - `y = ang_diff(bearing_B(t), bearing_A(t)) - ang_diff(bearing_B(t+1), bearing_A(t))` (deg/min)
    - `x_self = ang_diff(bearing_B(t-1), bearing_A(t)) - ang_diff(bearing_B(t), bearing_A(t))` (deg/min)
    - `x_causal = ln((clicks_A(t) + 1) / (clicks_A(t-1) + 1))`
    - `x_conc = ln((clicks_A(t+1) + 1) / (clicks_A(t) + 1))` (diagnostic)
    - `x_future = ln((clicks_A(t+2) + 1) / (clicks_A(t+1) + 1))` (negative control)

## Models, Inference, and Frozen Decision Criteria

- **Out-of-fold leave-one-cluster-out OLS:** `M0` (`y ~ 1 + x_self`), `M_causal`, `M_conc`, `M_future`.
- **Quad-weighted cluster SSE savings:** `S_causal(c) = SSE_0(c) - SSE_causal(c)` and `S_net(c) = SSE_future(c) - SSE_causal(c)`, tested by two-sided cluster sign-flip permutation (`N_PERM = 10,000`, `SplitMix64`, `SEED = 2027010209`) with 95% cluster-bootstrap CIs on pooled `%` gain (`N_BOOT = 5,000`).
- **Verdict = `SUPPORTED`** iff:
  1. **Primary `P1` (`(recorder, day)` clusters):** pooled causal gain `>= +0.50%`, 95% CI strictly `> 0`, `p_causal < 0.01`, AND net `causal - future` gain `> 0` with `p_net < 0.01`.
  2. **All four sensitivity checks (`G1`–`G4`)** (`G1`: confirmed `sperm` days; `G2`: distinct size `|pulses_A - pulses_B| >= 0.5 ms`; `G3`: mid-angle `45°–135°`; `G4`: leave-one-site-out) have pooled causal gain `> 0` and net `causal - future` gain `> 0`.
- Otherwise, **`NOT_SUPPORTED`**. Includes a built-in standardized `+0.10 SD` planted-signal power check (`y_planted = y + 0.10 * (SD(y)/SD(x_causal)) * x_causal`).
