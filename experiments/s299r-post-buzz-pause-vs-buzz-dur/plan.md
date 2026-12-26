# Frozen Plan · Buzz Duration vs. Post-Buzz Silent Pause Duration in Baseline Foraging (`S299R`)

- **Branch:** `research/s299r-post-buzz-pause-vs-buzz-dur`
- **Stage:** Stage 3 (within-whale baseline prey-capture buzz duration vs. post-buzz acoustic recovery pause; zero listener claim)
- **Source:** Pinned `S299R` supplement CSV verified by SHA-256 at runtime (never committed to Git):
  - `s299r_supplement.csv`: SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`
- **Question:** In strictly pre-exposure baseline foraging buzzes (`label == 'BUZZ'`, finite `pausedur > 0`) off northern Norway (`S299R`), does buzz duration (`ln(duration)`) predict the length of the immediately following silent pause (`ln(pausedur)`) after controlling for depth (`depth_km`), vertical speed (`vspeed_mean`), body pitch (`pitch_mean`), and dynamic body acceleration (`odba_rms`)?
- **Closest prior result & distinguishing observation:** Closest to `T-2979` and `T-2980` (regular-click kinematics on the same `S299R` strictly pre-exposure baseline); testing `ln(pausedur) ~ ln(duration)` specifically on `BUZZ` rows (with `G2` `pausedur <= 60.0 s` excluding dive-end surface breaks) distinguishes prey-handling / acoustic-recovery scaling with pursuit duration (`b > 0`) from fixed-duration pneumatic air recycling (`b ~ 0`).

## 1. Deduplication, Pre-Exposure Cut, and Clustering (Frozen)

1. Deduplicate `(ind, sfromtot)` keeping the first occurrence.
2. For each tag `ind`, find `t_sonar = min(sfromtot)` over rows with `ExposureType in {'CAS', 'HPS', 'MPS'}` (if any), and retain strictly pre-exposure rows (`sfromtot < t_sonar`).
3. Retain rows with `Focal == 'TRUE'`, `ExposureType == 'BP'`, `label == 'BUZZ'`, finite `duration > 0`, finite `pausedur > 0`, and finite `depth_first`, `depth_last`, `vspeed_mean`, `pitch_mean`, `odba_rms`.
4. Define `depth_mean = 0.5 * (depth_first + depth_last)` and `depth_km = depth_mean / 1000.0`.
5. Group concurrent same-day deployments into day-clusters by `ind[:8]`, retaining clusters with `>= 10` qualifying buzzes.

## 2. Test Statistic, Inference, and Guards (Frozen)

1. **Primary (`P1`):** Within each qualifying day-cluster, fit OLS `ln(pausedur) ~ 1 + ln(duration) + depth_km + vspeed_mean + pitch_mean + odba_rms` and extract the partial elasticity `b_dur`. Compute the equal-cluster mean `b_cluster`.
2. **Inference (seed `20261224`):**
   - Exact `2^K` two-sided cluster sign-flip `p_cluster`.
   - `500`-shift circular-shift `p_shift` (within each cluster sorted by `(ind, sfromtot)`, circularly shift `ln(pausedur)` by a random offset in `1..n-1`, refit OLS, average across clusters, two-sided `(ge + 1) / 501`).
   - 95% cluster-bootstrap CI (`2,000` resamples, linear quantiles).
3. **Guards:**
   - **`G1` (deep foraging `depth_first >= 200 m`):** Same partial OLS restricted to `depth_first >= 200.0 m` (`>= 10` buzzes/cluster).
   - **`G2` (short foraging pauses `pausedur <= 60.0 s`):** Same partial OLS restricted to `pausedur <= 60.0 s` (excluding surface/inter-dive breaks).
   - **`G3` (bivariate OLS):** `ln(pausedur) ~ 1 + ln(duration)` without covariates.
   - **`G4` (all-`BP` rows):** Same partial OLS on all deduplicated `BP` buzz rows without the `sfromtot < t_sonar` cut.
4. **Verification:** `--self-test` (null synthetic -> `p_cluster > 0.10`; true `+0.35` elasticity -> `b_cluster > 0.25`, `p_cluster < 0.01`; depth-confounded buzz duration with zero true partial slope -> `|b_cluster| < 0.08`, `p_cluster > 0.10`) + independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verifying cluster/row counts and `b_cluster` across `P1`, `G1`, `G2`, `G3`, and `G4` to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated on Primary `P1`)

- **`BUZZ_DUR_COUPLED_PAUSE`:** `|b_cluster| >= 0.10`, `p_cluster <= 0.025`, `p_shift <= 0.025`, AND persists (same sign, `p_cluster <= 0.05`) under both `G1` (`depth_first >= 200 m`) and `G2` (`pausedur <= 60.0 s`).
- **`NOT_SUPPORTED`:** `p_cluster > 0.05` OR `p_shift > 0.05` OR `|b_cluster| < 0.05`.
- **`INCONCLUSIVE`:** Otherwise.
