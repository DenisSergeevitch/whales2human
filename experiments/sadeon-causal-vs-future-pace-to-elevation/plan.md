# Pre-registered Plan: Cross-Channel Stage 4 Listener Test — Does a Neighbour's Click-Pace Speedup Predict Vertical Approach Toward Its Elevation Layer?

## Research Question (Stage 4: Listener, Cross-Channel Vertical Eavesdropping)

Across all 32 calibrated four-channel Atlantic seafloor deployments spanning 8 sites in `experiments/whale-minutes/` (`T-2986`, derived from `SADEON` + `S-AEON`), when two `paced` sperm whales `A` and `B` (`angle >= 15°` in horizontal bearing and `|height_B(t) - height_A(t)| >= 2.0°` in vertical elevation) are simultaneously tracked across four consecutive minutes `(t-1, t, t+1, t+2)`, does Whale `A`'s prior click-pace shift `dA(t) = ln(iv_A(t) / iv_A(t-1))` (negative = clicking faster / foraging surge) predict Whale `B`'s next-minute vertical approach velocity toward `A`'s fixed minute-`t` elevation layer (`y = |height_B(t) - height_A(t)| - |height_B(t+1) - height_A(t)|`) beyond `B`'s own prior vertical approach velocity (`x_self = |height_B(t-1) - height_A(t)| - |height_B(t) - height_A(t)|`) **and** strictly better than the unheard-future negative control `dA(t+2)`?

## Closest Prior Result and Discriminating Observation

Closest prior results are `T-5698` (`theories/failed/sadeon-causal-vs-future-pace-to-approach.md`, horizontal bearing approach after click-pace speedup) and `T-5699` (`theories/failed/sadeon-causal-vs-future-elevation-shift.md`, same-channel vertical elevation following) on the same `T-2986` encounters, plus `T-3368`/`T-3787` (`theories/current/pace-depth-choice.md`, `pace-crossover.md`, which examined depth choice on small local trios). Holding `height_A(t)` fixed removes kinematic leakage from `A`'s own vertical motion, requiring `|height_B(t) - height_A(t)| >= 2.0°` ensures distinct vertical layers, and pairing `B`'s own prior vertical approach velocity with unheard-future `dA(t+2)` isolates causal vertical acoustic eavesdropping from shared prey-layer or dive-phase dynamics.

## Data and Filtering (Frozen Before Scoring)

- **Input tables:** `experiments/whale-minutes/days.csv` (LF-normalized SHA-256) and all 96 `.csv.gz` files in `experiments/whale-minutes/{recordings,whales,minutes}/` (`T-2986`).
- **Track eligibility (`paced`):** Exact `T-2986` / `T-5698` criteria (`kind != "other"`, low-share `<15%` `pulses` downgrade, `fit >= 70.0`, `VAC` double-click exclusion, `0.5 <= uneven < 10.0`, `steady >= 60.0`).
- **Directed 4-minute quad `(A -> B, t)`:**
  - Same recording, `A != B`, both `paced`.
  - `A` has finite `bearing` and `height` at `t` and positive finite `interval` at `t-1, t, t+1, t+2`; `B` has finite `bearing` at `t` and finite `height` at `t-1, t, t+1`.
  - `round(ang_diff(bearing_A(t), bearing_B(t)), 9) >= 15.0°` and `round(abs(height_B(t) - height_A(t)), 9) >= 2.0°`.
  - Variables:
    - `y = |height_B(t) - height_A(t)| - |height_B(t+1) - height_A(t)|` (deg/min toward A's elevation)
    - `x_self = |height_B(t-1) - height_A(t)| - |height_B(t) - height_A(t)|` (deg/min)
    - `x_causal = ln(iv_A(t) / iv_A(t-1))`
    - `x_conc = ln(iv_A(t+1) / iv_A(t))` (diagnostic)
    - `x_future = ln(iv_A(t+2) / iv_A(t+1))` (negative control)

## Models, Inference, and Frozen Decision Criteria

- **Out-of-fold leave-one-cluster-out OLS:** `M0` (`y ~ 1 + x_self`), `M_causal`, `M_conc`, `M_future`.
- **Quad-weighted cluster SSE savings:** `S_causal(c) = SSE_0(c) - SSE_causal(c)` and `S_net(c) = SSE_future(c) - SSE_causal(c)`, tested by two-sided cluster sign-flip permutation (`N_PERM = 10,000`, `SplitMix64`, `SEED = 2027010212`) with 95% cluster-bootstrap CIs on pooled `%` gain (`N_BOOT = 5,000`).
- **Verdict = `SUPPORTED`** iff:
  1. **Primary `P1` (`(recorder, day)` clusters):** pooled causal gain `>= +0.50%`, 95% CI strictly `> 0`, `p_causal < 0.01`, AND net `causal - future` gain `> 0` with `p_net < 0.01`.
  2. **All four sensitivity checks (`G1`–`G4`)** (`G1`: confirmed `sperm` days; `G2`: distinct size `|pulses_A - pulses_B| >= 0.5 ms`; `G3`: wide horizontal angle `>= 45°`; `G4`: leave-one-site-out) have pooled causal gain `> 0` and net `causal - future` gain `> 0`.
- Otherwise, **`NOT_SUPPORTED`**. Includes a built-in standardized `-0.10 SD` planted-signal power check (`y_planted = y - 0.10 * (SD(y)/SD(x_causal)) * x_causal`).
