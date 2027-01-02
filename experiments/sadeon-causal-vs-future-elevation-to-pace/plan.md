# Pre-registered Plan: Cross-Channel Stage 4 Listener Test — Does a Neighbour's Vertical Elevation Shift Predict Next-Minute Click Pace?

## Research Question (Stage 4: Listener, Cross-Channel Vertical-to-Acoustic Coupling)

Across all 32 calibrated four-channel Atlantic seafloor deployments spanning 8 sites in `experiments/whale-minutes/` (`T-2986`, derived from `SADEON` + `S-AEON`), when two `paced` sperm whales `A` and `B` (`angle >= 15°`) are simultaneously tracked across four consecutive minutes `(t-1, t, t+1, t+2)`, does Whale `A`'s prior minute-to-minute vertical elevation-angle shift `dh_A(t) = height_A(t) - height_A(t-1)` (diving vs. ascending) predict Whale `B`'s next-minute click-pace shift `y = ln(iv_B(t+1) / iv_B(t))` beyond `B`'s own prior pace shift `x_self = ln(iv_B(t) / iv_B(t-1))` **and** strictly better than the unheard-future negative control `dh_A(t+2) = height_A(t+2) - height_A(t+1)`?

## Closest Prior Result and Discriminating Observation

Closest prior results are `T-5712` (`theories/failed/sadeon-causal-vs-future-pace-to-elevation.md`, testing the reverse direction `pace -> vertical approach`) and `T-5699` (`theories/failed/sadeon-causal-vs-future-elevation-shift.md`, same-channel `elevation -> elevation`) on the same `T-2986` archive. This test completes the cross-channel matrix by asking whether a neighbor's vertical dive/ascent shift (`dh_A(t)`) predicts a listener's next-minute click-pace adjustment (`d_log_iv_B(t+1)`), using quad-weighted cluster SSE savings, pooled-% cluster bootstrap, an explicit unheard-future control `dh_A(t+2)`, and a standardized `+0.10 SD` planted-signal power check.

## Data and Filtering (Frozen Before Scoring)

- **Input tables:** `experiments/whale-minutes/days.csv` (LF-normalized SHA-256) and all 96 `.csv.gz` files in `experiments/whale-minutes/{recordings,whales,minutes}/` (`T-2986`).
- **Track eligibility (`paced`):** Exact `T-2986` / `T-5712` criteria (`kind != "other"`, low-share `<15%` `pulses` downgrade, `fit >= 70.0`, `VAC` double-click exclusion, `0.5 <= uneven < 10.0`, `steady >= 60.0`).
- **Directed 4-minute quad `(A -> B, t)`:**
  - Same recording, `A != B`, both `paced`.
  - `A` has finite `bearing` at `t` and finite `height` at `t-1, t, t+1, t+2`; `B` has finite `bearing` at `t` and positive finite `interval` at `t-1, t, t+1`.
  - `round(ang_diff(bearing_A(t), bearing_B(t)), 9) >= 15.0°`.
  - Variables:
    - `y = ln(iv_B(t+1) / iv_B(t))`
    - `x_self = ln(iv_B(t) / iv_B(t-1))`
    - `x_causal = height_A(t) - height_A(t-1)`
    - `x_conc = height_A(t+1) - height_A(t)` (diagnostic)
    - `x_future = height_A(t+2) - height_A(t+1)` (negative control)

## Models, Inference, and Frozen Decision Criteria

- **Out-of-fold leave-one-cluster-out OLS:** `M0` (`y ~ 1 + x_self`), `M_causal`, `M_conc`, `M_future`.
- **Quad-weighted cluster SSE savings:** `S_causal(c) = SSE_0(c) - SSE_causal(c)` and `S_net(c) = SSE_future(c) - SSE_causal(c)`, tested by two-sided cluster sign-flip permutation (`N_PERM = 10,000`, `SplitMix64`, `SEED = 2027010219`) with 95% cluster-bootstrap CIs on pooled `%` gain (`N_BOOT = 5,000`).
- **Verdict = `SUPPORTED`** iff:
  1. **Primary `P1` (`(recorder, day)` clusters):** pooled causal gain `>= +0.50%`, 95% CI strictly `> 0`, `p_causal < 0.01`, AND net `causal - future` gain `> 0` with `p_net < 0.01`.
  2. **All four sensitivity checks (`G1`–`G4`)** (`G1`: confirmed `sperm` days; `G2`: distinct size `|pulses_A - pulses_B| >= 0.5 ms`; `G3`: wide angle `>= 45°`; `G4`: leave-one-site-out) have pooled causal gain `> 0` and net `causal - future` gain `> 0`.
- Otherwise, **`NOT_SUPPORTED`**. Includes a built-in standardized `+0.10 SD` planted-signal power check (`y_planted = y + 0.10 * (SD(y)/SD(x_causal)) * x_causal`).
