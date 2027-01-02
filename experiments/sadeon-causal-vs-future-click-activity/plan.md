# Pre-registered Plan: Causal vs. Unheard-Future Click-Activity Shift Prediction Across Atlantic Seafloor Sites

## Research Question (Stage 4: Listener)

Across all 32 calibrated four-channel Atlantic seafloor deployments in `experiments/whale-minutes/` (`T-2986`, derived from `SADEON` + `S-AEON`), when two `paced` sperm whales `A` and `B` separated by at least `15°` in bearing are simultaneously tracked across four consecutive minutes `(t-1, t, t+1, t+2)`, does Whale `A`'s prior minute-to-minute log click-activity shift `dC_A(t) = ln((clicks_A(t) + 1) / (clicks_A(t-1) + 1))` predict Whale `B`'s next-minute log click-activity shift `dC_B(t+1) = ln((clicks_B(t+1) + 1) / (clicks_B(t) + 1))` beyond `B`'s own prior shift `dC_B(t)` **and** strictly better than the unheard-future negative control `dC_A(t+2) = ln((clicks_A(t+2) + 1) / (clicks_A(t+1) + 1))`?

## Closest Prior Result and Discriminating Observation

Closest prior results are `T-5687` (`theories/failed/sadeon-causal-vs-future-pace-shift.md`, which tested steady inter-click-interval pace `ln(interval)` on the same `T-2986` encounters) and `T-2069` (`theories/failed/start-stop.md`, which tested binary track starts and stops). Unlike steady inter-click interval (`interval`), minute-level click counts (`clicks`) capture graded foraging-activity fluctuations—brief pauses, partial-minute silence, and buzz-related click-rate surges—within continuous tracks. Sharing the calibrated `T-2986` Atlantic seafloor encounters, this test pairs `B`'s own prior shift `dC_B(t)` with an explicit unheard-future control `dC_A(t+2)` and upgrades the cluster test statistic (following reviewer feedback on `T-5689`) to **quad-count-weighted cluster SSE savings** (`S_causal(c) = SSE_0(c) - SSE_causal(c)`) with cluster-bootstrapped pooled `%` MSE gain, preventing tiny `<10`-quad clusters from drowning out statistical power.

## Data and Filtering (Frozen Before Scoring)

- **Input tables:** `experiments/whale-minutes/days.csv` (LF-normalized SHA-256 for OS-independent checksums) and all 96 `.csv.gz` files in `experiments/whale-minutes/{recordings,whales,minutes}/` (`T-2986`).
- **Track eligibility (`paced`):** Exact `T-2986` / `T-5687` / `T-5689` / `T-5691` criteria:
  - Exclude `days.csv` days with `kind == "other"`, and downgrade `kind == "sperm"` days where `< 15%` of non-double-click tracks have `pulses`.
  - Exclude recordings with `fit < 70.0` (or missing `fit`).
  - Exclude `VAC2018-510` / `VAC2019-510` double-click tracks (`interval >= 1.4` and `low >= 0.9`).
  - Require `0.5 <= uneven < 10.0` and `steady >= 60.0`.
- **Directed 4-minute quad `(A -> B, t)`:**
  - Same recording, `A != B`, both `paced`.
  - Both `A` and `B` have finite `bearing` and non-negative `clicks` at minutes `t-1, t, t+1`, and `A` also has non-negative `clicks` at minute `t+2`.
  - Angular separation at minute `t`: `ang_diff(bearing_A(t), bearing_B(t)) >= 15.0°`.
  - Variables:
    - `y = ln((clicks_B(t+1) + 1) / (clicks_B(t) + 1))`
    - `x_self = ln((clicks_B(t) + 1) / (clicks_B(t-1) + 1))`
    - `x_causal = ln((clicks_A(t) + 1) / (clicks_A(t-1) + 1))`
    - `x_conc = ln((clicks_A(t+1) + 1) / (clicks_A(t) + 1))` (diagnostic only)
    - `x_future = ln((clicks_A(t+2) + 1) / (clicks_A(t+1) + 1))` (negative control)

## Models, Inference, and Frozen Decision Criteria

- **Out-of-fold leave-one-cluster-out OLS:**
  - `M0`: `y ~ 1 + x_self`
  - `M_causal`: `y ~ 1 + x_self + x_causal`
  - `M_conc`: `y ~ 1 + x_self + x_conc`
  - `M_future`: `y ~ 1 + x_self + x_future`
- **Cluster-level weighted statistic:** For each cluster `c`, compute cluster-total SSE saving `S_causal(c) = SSE_0(c) - SSE_causal(c)`, `S_future(c) = SSE_0(c) - SSE_future(c)`, and `S_net(c) = SSE_future(c) - SSE_causal(c)`. Test `sum_c S_causal(c)` and `sum_c S_net(c)` via two-sided cluster sign-flip permutation (`N_PERM = 10,000`, deterministic `SplitMix64`, `SEED = 2027010205`), and compute 95% cluster-bootstrap CIs on pooled `%` MSE gain (`N_BOOT = 5,000`).
- **Verdict = `SUPPORTED`** if and only if **all** of the following hold:
  1. **Primary `P1` (all eligible `paced` quads, `angle >= 15°`, `(recorder, day)` clusters):**
     - Pooled causal MSE gain `>= +0.50%` with 95% cluster-bootstrap CI strictly `> 0` and weighted sign-flip `p_causal < 0.01`,
     - Net pooled `causal - future` gain `> 0` with weighted sign-flip `p_net < 0.01`.
  2. **All four sensitivity checks (`G1`–`G4`)** have pooled causal gain `> 0` and net `causal - future` gain `> 0`:
     - `G1`: Confirmed `sperm` days only (`kind == "sperm"`).
     - `G2`: Distinct body sizes (`|pulses_A - pulses_B| >= 0.5 ms`).
     - `G3`: Wide angular separation (`ang_diff >= 45.0°`).
     - `G4`: Leave-one-site-out across all Atlantic sites (`site` cluster).
- Otherwise, **`NOT_SUPPORTED`**. Also report a planted-signal power check (`y_planted = y + 0.10 * x_causal` on the real `P1` quads) to document the exact sensitivity of the test.
