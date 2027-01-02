# Pre-registered Plan: Unbiased Interior-Minute Test of Hunting Click Activity After a Male Slow-Click Bout Onset Across Atlantic Sites

## Research Question (Stage 4: Listener)

Across all 32 calibrated four-channel Atlantic seafloor deployments in `experiments/whale-minutes/` (`T-2986`, derived from `SADEON` + `S-AEON`), when a male slow-click bout begins inside minute `t` (`experiments/whale-minutes/slow/*.csv.gz`) and a simultaneously tracked `paced` hunting sperm whale `B` (`>= 15°` bearing separation) is strictly **interior** to its track (present at all five consecutive minutes `t-2, t-1, t, t+1, t+2`, eliminating track-start and track-end partial-minute truncation), does `B`'s post-onset vs. pre-onset log click rate `d_clicks = ln((clicks_B(t+1) + 1) / (clicks_B(t-1) + 1))` shift relative to zero **and** relative to the matched non-onset interior baseline `d_clicks_base` of the same deployment?

## Closest Prior Result and Discriminating Observation

Closest prior result is `T-5707` (`theories/failed/sadeon-slow-click-onset-activity-pace.md`), which compared `t+1` vs `t-1` across 6 Atlantic sites and discovered that requiring only `(t-1, t, t+1)` inherits a `+0.1855` partial-minute track-start truncation bias across all 46,035 non-onset triples in `minutes/`, whereas requiring interior `(t-2, t-1, t, t+1, t+2)` eliminates that bias (`-0.0101` across 18,536 interior triples). This follow-up freezes the **interior-minute (`t-2..t+2`)** requirement BEFORE scoring and additionally subtracts the matched non-onset interior baseline `b_rec` computed from all non-onset interior triples of the same recorder (`d_adj = d_clicks - b_rec`), providing a completely debiased multi-site test of whether hunting whales pause or accelerate clicking after a male slow-click onset.

## Data and Filtering (Frozen Before Scoring)

- **Input tables:** `experiments/whale-minutes/days.csv` (LF-normalized SHA-256) and all 128 `.csv.gz` files in `experiments/whale-minutes/{recordings,whales,minutes,slow}/` (`T-2986`).
- **Listener track eligibility (`paced`):** Exact `T-2986` / `T-5707` criteria (`kind != "other"`, low-share `<15%` `pulses` downgrade, `fit >= 70.0`, `VAC` double-click exclusion, `0.5 <= uneven < 10.0`, `steady >= 60.0`).
- **Interior `(slow-click bout, listener B)` pair:**
  - Same recording, `t = int(float(begin) // 60)`.
  - Listener `B` has finite `bearing` at `t` with `round(ang_diff(bearing_B(t), bearing_slow), 9) >= 15.0°`, AND has non-negative `clicks` at all five consecutive minutes `t-2, t-1, t, t+1, t+2`.
  - For each recorder, compute `b_rec` = mean of `ln((clicks(m+1)+1)/(clicks(m-1)+1))` across all interior `(m-2..m+2)` minutes of `paced` tracks on that recorder that are NOT within `±2` minutes of any slow-click onset in that recording.
  - Primary outcome: `d_adj = ln((clicks_B(t+1) + 1) / (clicks_B(t-1) + 1)) - b_rec`.
  - Secondary diagnostic: raw interior `d_raw = ln((clicks_B(t+1) + 1) / (clicks_B(t-1) + 1))`.

## Inference and Frozen Decision Criteria

- **Pair-weighted cluster sign-flip permutation:** For each cluster `c` (`(recorder, day)` in `P1`, `G1`–`G3`; `site` in `G4`), compute `S(c) = sum_{i in c} d_adj_i` and `n(c)`, test `sum_c S(c)` via two-sided cluster sign-flip permutation (`N_PERM = 10,000`, `SplitMix64`, `SEED = 2027010211`), and compute 95% cluster-bootstrap CIs on the pair-weighted grand mean (`N_BOOT = 5,000`).
- **Verdict = `SUPPORTED`** if and only if **all** of the following hold:
  1. **Primary `P1` (all interior pairs, `sep >= 15°`):** `|mean_d_adj| >= 0.05` (~5% shift), 95% CI excludes `0`, and weighted sign-flip `p < 0.01`.
  2. **All four sensitivity checks (`G1`–`G4`)** share the same sign as `P1` with `|mean_d_adj| >= 0.03`:
     - `G1`: Confirmed `sperm` days only (`kind == "sperm"`).
     - `G2`: Clear slow-click bouts (`clicks >= 7` and `scatter <= 0.15`).
     - `G3`: Wide angular separation (`sep >= 45°`).
     - `G4`: Site-clustered across all Atlantic sites (`site` cluster).
- Otherwise, **`NOT_SUPPORTED`**. Includes a built-in planted `-20%` click-rate drop power check (`d_adj + ln(0.80)`).
