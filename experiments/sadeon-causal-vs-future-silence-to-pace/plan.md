# Pre-registered Plan: Does a Neighbour Going Silent Predict a Sperm Whale's Next-Minute Click-Pace Shift Beyond Own Trend and an Unheard-Future Silence Control?

## Research Question (Stage 4: Listener, Discrete Neighbour-Silence Cue)

Across all 32 calibrated four-channel Atlantic seafloor deployments spanning 8 sites in `experiments/whale-minutes/` (`T-2986`, derived from `SADEON` + `S-AEON`), when Whale `B` is continuously tracked (`paced`) with valid click intervals across four consecutive minutes `(t-1, t, t+1, t+2)` (ensuring the recording remains active through `t+2`) and a simultaneously tracked `paced` neighbor `A` (`angle >= 15°` at minute `t`) is active at `(t-1, t)`, does `A` **going silent / disappearing** in minute `t+1` (`I_stop_causal = 1` if `A` has no tracked row at `t+1`, `0` if `A` is present at `t+1`) predict Whale `B`'s click-pace shift `y = ln(iv_B(t+1) / iv_B(t))` beyond `B`'s own prior pace shift `x_self = ln(iv_B(t) / iv_B(t-1))` **and** strictly better than the **unheard-future silence control** (`I_stop_future = 1` if `A` is present at `t+1` and disappears at `t+2`, `0` otherwise)?

## Closest Prior Result and Discriminating Observation

Closest prior results are `T-2069` (`theories/failed/start-stop.md`, which tested whether `B` *stops clicking* within 1 minute of `A` stopping) and `T-1229` (`theories/current/companion-stop.md`, which tested whether `B` ends its hunt sooner after `A` stops). Neither tested whether a continuously clicking listener `B` **modulates its click pace** (e.g., slowing down to listen or speeding up when a competitor falls silent) across all 8 calibrated Atlantic sites. Requiring `B` to be tracked through `t+2` guarantees the recording did not end at `t+1` or `t+2`, and pairing `I_stop_causal` (disappearance at `t+1`) with `I_stop_future` (disappearance at `t+2`, unheard during `t -> t+1`) separates causal acoustic response to silence from shared dive-end or propagation-loss drift.

## Data and Filtering (Frozen Before Scoring)

- **Input tables:** `experiments/whale-minutes/days.csv` (LF-normalized SHA-256) and all 96 `.csv.gz` files in `experiments/whale-minutes/{recordings,whales,minutes}/` (`T-2986`).
- **Track eligibility (`paced`):** Exact `T-2986` / `T-5695` criteria (`kind != "other"`, low-share `<15%` `pulses` downgrade, `fit >= 70.0`, `VAC` double-click exclusion, `0.5 <= uneven < 10.0`, `steady >= 60.0`).
- **Directed pair-minute `(A -> B, t)`:**
  - Same recording, `A != B`, both `paced`.
  - `B` has positive finite `interval` at `t-1, t, t+1`, finite `bearing` at `t`, and is present in `minutes/` at `t+2` (confirming recording continues through `t+2`).
  - `A` is present in `minutes/` at `t-1` and `t`, with finite `bearing` at `t` and `round(ang_diff(bearing_A(t), bearing_B(t)), 9) >= 15.0°`.
  - Variables:
    - `y = ln(iv_B(t+1) / iv_B(t))`
    - `x_self = ln(iv_B(t) / iv_B(t-1))`
    - `x_causal = 1.0 if (t + 1) not in ma else 0.0` (`A` stops/disappears at `t+1`)
    - `x_future = 1.0 if ((t + 1) in ma and (t + 2) not in ma) else 0.0` (`A` continues at `t+1` and disappears at `t+2`, unheard during `t -> t+1`)

## Models, Inference, and Frozen Decision Criteria

- **Out-of-fold leave-one-cluster-out OLS:** `M0` (`y ~ 1 + x_self`), `M_causal` (`y ~ 1 + x_self + x_causal`), `M_future` (`y ~ 1 + x_self + x_future`).
- **Quad-weighted cluster SSE savings:** `S_causal(c) = SSE_0(c) - SSE_causal(c)` and `S_net(c) = SSE_future(c) - SSE_causal(c)`, tested by two-sided cluster sign-flip permutation (`N_PERM = 10,000`, `SplitMix64`, `SEED = 2027010218`) with 95% cluster-bootstrap CIs on pooled `%` gain (`N_BOOT = 5,000`).
- **Verdict = `SUPPORTED`** iff:
  1. **Primary `P1` (`(recorder, day)` clusters):** pooled causal gain `>= +0.50%`, 95% CI strictly `> 0`, `p_causal < 0.01`, AND net `causal - future` gain `> 0` with `p_net < 0.01`.
  2. **All four sensitivity checks (`G1`–`G4`)** (`G1`: confirmed `sperm` days; `G2`: distinct size `|pulses_A - pulses_B| >= 0.5 ms`; `G3`: wide angle `>= 45°`; `G4`: leave-one-site-out) have pooled causal gain `> 0` and net `causal - future` gain `> 0`.
- Otherwise, **`NOT_SUPPORTED`**. Includes a built-in planted-signal power check (`y_planted = y + 0.05 * x_causal`, i.e., a `+5%` pace slowing when a neighbor falls silent).
