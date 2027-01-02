# Pre-registered Plan: Do Hunting Sperm Whales Change Click Rate or Click Pace After a Male Slow-Click Bout Onset Across 6 Atlantic Sites?

## Research Question (Stage 4: Listener)

Across all 32 calibrated four-channel Atlantic seafloor deployments in `experiments/whale-minutes/` (`T-2986`, derived from `SADEON` + `S-AEON`), when a male slow-click bout begins inside minute `t` (`experiments/whale-minutes/slow/*.csv.gz`), does a simultaneously tracked `paced` hunting sperm whale `B` (`>= 15°` bearing separation) change its strictly post-onset (`t+1`) vs. strictly pre-onset (`t-1`) log click rate `d_clicks = ln((clicks_B(t+1) + 1) / (clicks_B(t-1) + 1))` (primary) or log click interval `d_pace = ln(iv_B(t+1) / iv_B(t-1))` (secondary diagnostic)?

## Closest Prior Result and Discriminating Observation

Closest prior results are `T-2038` (`discoveries/slow-click-listeners.md`, which tested binary clicking share at the Northeast Channel `AEON` alone) and `T-5692` (`theories/failed/sadeon-slow-click-onset-steering.md`, which tested post-onset angular steering acceleration across 6 Atlantic sites). Sharing the recalibrated `T-2986` multi-site Atlantic seafloor tables (`days.csv` + `recordings`/`whales`/`minutes`/`slow` `.csv.gz`), this test expands click-rate and click-pace testing beyond the single AEON site to all 6 Atlantic sites where slow-click bouts overlap with `paced` hunting tracks, compares the **strictly post-onset minute `t+1` directly against the strictly pre-onset minute `t-1`** (eliminating partial-minute contamination inside onset minute `t`), uses **pair-weighted cluster sign-flip permutation** (preventing tiny 1-pair clusters from drowning out power), and includes a built-in **planted `-20%` click-rate drop power check** (`d_clicks_planted = d_clicks + ln(0.80)`).

## Data and Filtering (Frozen Before Scoring)

- **Input tables:** `experiments/whale-minutes/days.csv` (LF-normalized SHA-256) and all 128 `.csv.gz` files in `experiments/whale-minutes/{recordings,whales,minutes,slow}/` (`T-2986`).
- **Listener track eligibility (`paced`):** Exact `T-2986` / `T-5692` criteria (`kind != "other"`, low-share `<15%` `pulses` downgrade, `fit >= 70.0`, `VAC` double-click exclusion, `0.5 <= uneven < 10.0`, `steady >= 60.0`).
- **Eligible `(slow-click bout, listener B)` pair:**
  - Same recording, `t = int(float(begin) // 60)`.
  - Listener `B` has finite `bearing` at `t` with `round(ang_diff(bearing_B(t), bearing_slow), 9) >= 15.0°`, and non-negative `clicks` at both `t-1` and `t+1`.
  - Primary outcome: `d_clicks = ln((clicks_B(t+1) + 1) / (clicks_B(t-1) + 1))`.
  - Secondary diagnostic (on the subset with positive finite `interval` at both `t-1` and `t+1`): `d_pace = ln(iv_B(t+1) / iv_B(t-1))`.

## Inference and Frozen Decision Criteria

- **Pair-weighted cluster sign-flip permutation:** For each cluster `c` (`(recorder, day)` in `P1`, `G1`–`G3`; `site` in `G4`), compute the cluster sum `S(c) = sum_{i in c} d_clicks_i` and cluster count `n(c)`, and test `sum_c S(c)` via two-sided cluster sign-flip permutation (`N_PERM = 10,000`, `SplitMix64`, `SEED = 2027010210`) alongside a 95% cluster-bootstrap CI on the pair-weighted grand mean `sum_c S(c) / sum_c n(c)` (`N_BOOT = 5,000`).
- **Verdict = `SUPPORTED`** if and only if **all** of the following hold:
  1. **Primary `P1` (all eligible pairs, `sep >= 15°`):** `|mean_d_clicks| >= 0.05` (~5% click-rate shift), 95% cluster-bootstrap CI excludes `0`, and weighted sign-flip `p < 0.01`.
  2. **All four sensitivity checks (`G1`–`G4`)** share the same sign as `P1` with `|mean_d_clicks| >= 0.03`:
     - `G1`: Confirmed `sperm` days only (`kind == "sperm"`).
     - `G2`: Clear slow-click bouts (`clicks >= 7` and `scatter <= 0.15`).
     - `G3`: Wide angular separation (`sep >= 45°`).
     - `G4`: Site-clustered across all Atlantic sites (`site` cluster).
- Otherwise, **`NOT_SUPPORTED`**. Includes a built-in planted `-20%` click-rate drop power check (`d_clicks + ln(0.80)`).
