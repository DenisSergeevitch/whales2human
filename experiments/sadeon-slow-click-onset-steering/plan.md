# Pre-registered Plan: Do Hunting Sperm Whales Steer Toward or Away From a Male Slow-Click Bout Onset?

## Research Question (Stage 4: Listener)

Across all 32 calibrated four-channel Atlantic seafloor deployments in `experiments/whale-minutes/` (`T-2986`, derived from `SADEON` + `S-AEON`), when a male slow-click bout begins in minute `t` (`experiments/whale-minutes/slow/*.csv.gz`), does a simultaneously tracked `paced` hunting sperm whale `B` (`15° <= sep(t) <= 165°` from the slow-click caller's bearing) accelerate its angular approach toward or away from the caller in the minute after onset compared to its own pre-onset angular drift (`delta_steer = [sep(t) - sep(t+1)] - [sep(t-1) - sep(t)]`)?

## Closest Prior Result and Discriminating Observation

Closest prior results are `T-2038` (`discoveries/slow-click-listeners.md`) and `T-3626` (`theories/current/steering-onset.md`), which tested bearing drift relative to male slow clicks solely at the Northeast Channel (`AEON`) and explicitly left a **post-onset change in steering** open (`only 31 pairs had four complete later windows and two complete earlier ones`, change `-0.060°/min`, 95% CI `-0.270` to `+0.123`). Sharing the recalibrated `T-2986` multi-site Atlantic seafloor tables (`days.csv` + `recordings`/`whales`/`minutes`/`slow` `.csv.gz`), this test expands across all Atlantic sites where slow-click bouts and `paced` hunting tracks overlap and measures the **within-track onset acceleration** `delta_steer = v_post - v_pre` relative to `B`'s own pre-onset velocity `v_pre`, using the handedness-invariant angular separation `sep(m) = ang_diff(bearing_B(m), bearing_slow)` (invariant to recorder bearing handedness reversals in `#3158` and bounded away from the `0°`/`180°` fold via `15° <= sep(t) <= 165°`). A causal steering response predicts nonzero `delta_steer` (`> 0` approach, `< 0` avoidance), whereas unperturbed swimming predicts `E[delta_steer] = 0`.

## Data and Filtering (Frozen Before Scoring)

- **Input tables:** `experiments/whale-minutes/days.csv` and all 128 `.csv.gz` files in `experiments/whale-minutes/{recordings,whales,minutes,slow}/` (`T-2986`).
- **Listener track eligibility (`paced`):** Exact `T-2986` / `T-5687` / `T-5689` / `T-5691` criteria:
  - Exclude `days.csv` days with `kind == "other"`, and downgrade `kind == "sperm"` days where `< 15%` of non-double-click tracks have `pulses`.
  - Exclude recordings with `fit < 70.0` (or missing `fit`).
  - Exclude `VAC2018-510` / `VAC2019-510` double-click tracks (`interval >= 1.4` and `low >= 0.9`).
  - Require `0.5 <= uneven < 10.0` and `steady >= 60.0`.
- **Eligible `(slow-click bout, listener B)` pair:**
  - Same recording, `t = int(float(begin) // 60)`.
  - Listener `B` has finite `bearing` at minutes `t-1`, `t`, and `t+1`.
  - Caller slow-click `bearing_slow` is finite and `15.0° <= sep(t) <= 165.0°` where `sep(m) = abs((bearing_B(m) - bearing_slow + 180) % 360 - 180)`.
- **Primary outcome (degrees/min):**
  - `v_pre = sep(t-1) - sep(t)` (positive = closing angular gap before onset)
  - `v_post = sep(t) - sep(t+1)` (positive = closing angular gap after onset)
  - `delta_steer = v_post - v_pre`
- **Secondary diagnostic (degrees/min):**
  - `delta_abs_turn = |wrap(bearing_B(t+1) - bearing_B(t))| - |wrap(bearing_B(t) - bearing_B(t-1))|` (change in unsigned turn rate in either direction).

## Inference and Frozen Decision Criteria

- **Clustering unit:** `(recorder, day)` cluster (`P1`, `G1`–`G3`) and `site` cluster (`G4`). Within each cluster, compute the unweighted mean of `delta_steer` across all eligible pairs in that cluster; test the grand mean across clusters with a two-sided exact sign-flip permutation test (`N_PERM = 10,000`, deterministic `SplitMix64`, `SEED = 2027010204`) and cluster percentile bootstrap 95% CI (`N_BOOT = 5,000`).
- **Verdict = `SUPPORTED`** if and only if **all** of the following hold:
  1. **Primary `P1` (all eligible pairs, `15° <= sep(t) <= 165°`):** `|mean_cluster(delta_steer)| >= 0.50 deg/min` AND two-sided sign-flip `p < 0.01`.
  2. **All four sensitivity checks (`G1`–`G4`)** have the same sign as `P1` and `|mean_cluster(delta_steer)| >= 0.25 deg/min`:
     - `G1`: Confirmed `sperm` days only (`kind == "sperm"`).
     - `G2`: Clear slow-click bouts (`clicks >= 7` and `scatter <= 0.15`).
     - `G3`: Mid-range angular separation (`45° <= sep(t) <= 135°`).
     - `G4`: Site-clustered mean across all Atlantic sites (`site` cluster).
- Otherwise, the verdict is **`NOT_SUPPORTED`**.
