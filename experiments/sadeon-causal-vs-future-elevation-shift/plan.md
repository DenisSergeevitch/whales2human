# Pre-registered Plan: Causal vs. Unheard-Future Vertical Elevation-Angle Shift Prediction Across 8 Atlantic Seafloor Sites

## Research Question (Stage 4: Listener)

Across all 32 calibrated four-channel Atlantic seafloor deployments spanning 8 sites in `experiments/whale-minutes/` (`T-2986`, derived from `SADEON` + `S-AEON`), when two `paced` sperm whales `A` and `B` separated by at least `15°` in bearing are tracked across four consecutive minutes `(t-1, t, t+1, t+2)` with measured vertical elevation angles (`height`, degrees above/below horizon), does Whale `A`'s prior minute-to-minute elevation shift `dh_A(t) = height_A(t) - height_A(t-1)` predict Whale `B`'s next-minute elevation shift `dh_B(t+1) = height_B(t+1) - height_B(t)` beyond `B`'s own prior elevation velocity `dh_B(t)` **and** strictly better than the unheard-future negative control `dh_A(t+2) = height_A(t+2) - height_A(t+1)`?

## Closest Prior Result and Discriminating Observation

Closest prior result is `T-5689` (`theories/failed/sadeon-causal-vs-future-depth-shift.md`), which tested 3D `depth` shifts on the subset of `T-2986` deployments where surface-reflected echoes yielded absolute depth (`4,424` quads across `57` clusters at 2 sites / 5 deployments), and used unweighted cluster means in raw `m²`. By contrast, direct-path vertical elevation angle (`height`) is available across **all 8 Atlantic sites** (`~19,500` quads across `~345` clusters—4.4× more quads and 4× more sites) without requiring surface-echo 3D depth inversion. Using our upgraded **quad-weighted cluster SSE savings** and cluster-bootstrapped pooled `%` MSE gain with an explicit unheard-future negative control `dh_A(t+2)` and built-in planted-signal power check (`slope = +0.10`), this test separates causal vertical following (`delta_causal > 0` and `delta_causal > delta_future`) from time-symmetric shared dive-phase or prey-layer synchrony (`delta_causal <= delta_future`).

## Data and Filtering (Frozen Before Scoring)

- **Input tables:** `experiments/whale-minutes/days.csv` (LF-normalized SHA-256) and all 96 `.csv.gz` files in `experiments/whale-minutes/{recordings,whales,minutes}/` (`T-2986`).
- **Track eligibility (`paced`):** Exact `T-2986` / `T-5695` criteria (`kind != "other"`, low-share `<15%` `pulses` downgrade, `fit >= 70.0`, `VAC` double-click exclusion, `0.5 <= uneven < 10.0`, `steady >= 60.0`).
- **Directed 4-minute quad `(A -> B, t)`:**
  - Same recording, `A != B`, both `paced`.
  - Both `A` and `B` have finite `bearing` and finite `height` at minutes `t-1, t, t+1`, and `A` also has finite `height` at minute `t+2`.
  - Angular separation at minute `t`: `round(ang_diff(bearing_A(t), bearing_B(t)), 9) >= 15.0°`.
  - Variables (degrees per minute):
    - `y = height_B(t+1) - height_B(t)`
    - `x_self = height_B(t) - height_B(t-1)`
    - `x_causal = height_A(t) - height_A(t-1)`
    - `x_conc = height_A(t+1) - height_A(t)` (diagnostic)
    - `x_future = height_A(t+2) - height_A(t+1)` (negative control)

## Models, Inference, and Frozen Decision Criteria

- **Out-of-fold leave-one-cluster-out OLS:** `M0` (`y ~ 1 + x_self`), `M_causal`, `M_conc`, `M_future`.
- **Quad-weighted cluster SSE savings:** `S_causal(c) = SSE_0(c) - SSE_causal(c)` and `S_net(c) = SSE_future(c) - SSE_causal(c)`, tested by two-sided cluster sign-flip permutation (`N_PERM = 10,000`, `SplitMix64`, `SEED = 2027010208`) with 95% cluster-bootstrap CIs on pooled `%` gain (`N_BOOT = 5,000`).
- **Verdict = `SUPPORTED`** iff:
  1. **Primary `P1` (`(recorder, day)` clusters):** pooled causal gain `>= +0.50%`, 95% CI strictly `> 0`, `p_causal < 0.01`, AND net `causal - future` gain `> 0` with `p_net < 0.01`.
  2. **All four sensitivity checks (`G1`–`G4`)** (`G1`: confirmed `sperm` days; `G2`: distinct size `|pulses_A - pulses_B| >= 0.5 ms`; `G3`: wide angle `>= 45°`; `G4`: leave-one-site-out) have pooled causal gain `> 0` and net `causal - future` gain `> 0`.
- Otherwise, **`NOT_SUPPORTED`**. Includes a built-in planted-signal power check (`y_planted = y + 0.10 * x_causal` on real `P1` quads).
