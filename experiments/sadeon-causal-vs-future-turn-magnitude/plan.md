# Pre-registered Plan: Causal vs. Unheard-Future Unsigned Maneuver-Magnitude Prediction Across 8 Atlantic Seafloor Sites

## Research Question (Stage 4: Listener)

Across all 32 calibrated four-channel Atlantic seafloor deployments spanning 8 sites in `experiments/whale-minutes/` (`T-2986`, derived from `SADEON` + `S-AEON`), when two `paced` sperm whales `A` and `B` separated by at least `15°` in bearing are tracked across four consecutive minutes `(t-1, t, t+1, t+2)`, does Whale `A`'s prior unsigned horizontal turn magnitude `|dtheta_A(t)| = |wrap(bearing_A(t) - bearing_A(t-1))|` (active maneuvering intensity in either direction) predict Whale `B`'s next-minute unsigned turn magnitude `|dtheta_B(t+1)|` beyond `B`'s own prior turn magnitude `|dtheta_B(t)|` **and** strictly better than the unheard-future negative control `|dtheta_A(t+2)|`?

## Closest Prior Result and Discriminating Observation

Closest prior result is `T-5691` (`theories/failed/sadeon-causal-vs-future-bearing-turn.md`), which tested **signed** left/right bearing turns (`dtheta_A(t) -> dtheta_B(t+1)`) on the same `T-2986` encounters and showed that the weak signed turn correlation (`+0.0857%`, `p = 0.0002`) is 100% time-symmetric (`future = +0.0732%`, `net p = 0.8087`). However, if a hunting whale reacts to a neighbor's abrupt maneuvering (prey pursuit or startle) by turning sharply in **either** direction (or freezing its course), signed turn covariance averages to zero while unsigned turn magnitude `|dtheta|` captures the coupling. Using our upgraded quad-weighted cluster SSE savings, pooled-% cluster bootstrap, unheard-future control `|dtheta_A(t+2)|`, and built-in planted `slope = +0.10` power check, this test cleanly separates causal maneuver contagion from time-symmetric environmental or geometric speed effects.

## Data and Filtering (Frozen Before Scoring)

- **Input tables:** `experiments/whale-minutes/days.csv` (LF-normalized SHA-256) and all 96 `.csv.gz` files in `experiments/whale-minutes/{recordings,whales,minutes}/` (`T-2986`).
- **Track eligibility (`paced`):** Exact `T-2986` / `T-5695` criteria (`kind != "other"`, low-share `<15%` `pulses` downgrade, `fit >= 70.0`, `VAC` double-click exclusion, `0.5 <= uneven < 10.0`, `steady >= 60.0`).
- **Directed 4-minute quad `(A -> B, t)`:**
  - Same recording, `A != B`, both `paced`.
  - Both `A` and `B` have finite `bearing` at minutes `t-1, t, t+1`, and `A` also has finite `bearing` at minute `t+2`.
  - `round(ang_diff(bearing_A(t), bearing_B(t)), 9) >= 15.0°`.
  - Variables (unsigned degrees per minute):
    - `y = |wrap(bearing_B(t+1) - bearing_B(t))|`
    - `x_self = |wrap(bearing_B(t) - bearing_B(t-1))|`
    - `x_causal = |wrap(bearing_A(t) - bearing_A(t-1))|`
    - `x_conc = |wrap(bearing_A(t+1) - bearing_A(t))|` (diagnostic)
    - `x_future = |wrap(bearing_A(t+2) - bearing_A(t+1))|` (negative control)

## Models, Inference, and Frozen Decision Criteria

- **Out-of-fold leave-one-cluster-out OLS:** `M0` (`y ~ 1 + x_self`), `M_causal`, `M_conc`, `M_future`.
- **Quad-weighted cluster SSE savings:** `S_causal(c) = SSE_0(c) - SSE_causal(c)` and `S_net(c) = SSE_future(c) - SSE_causal(c)`, tested by two-sided cluster sign-flip permutation (`N_PERM = 10,000`, `SplitMix64`, `SEED = 2027010214`) with 95% cluster-bootstrap CIs on pooled `%` gain (`N_BOOT = 5,000`).
- **Verdict = `SUPPORTED`** iff:
  1. **Primary `P1` (`(recorder, day)` clusters):** pooled causal gain `>= +0.50%`, 95% CI strictly `> 0`, `p_causal < 0.01`, AND net `causal - future` gain `> 0` with `p_net < 0.01`.
  2. **All four sensitivity checks (`G1`–`G4`)** (`G1`: confirmed `sperm` days; `G2`: distinct size `|pulses_A - pulses_B| >= 0.5 ms`; `G3`: wide angle `>= 45°`; `G4`: leave-one-site-out) have pooled causal gain `> 0` and net `causal - future` gain `> 0`.
- Otherwise, **`NOT_SUPPORTED`**. Includes a built-in planted-signal power check (`y_planted = y + 0.10 * x_causal`).
