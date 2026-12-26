# Frozen Plan · Body Pitch vs. Regular Click Pace After Controlling for Depth, Vertical Speed, ODBA, and Duration (`S299R`)

- **Branch:** `research/s299r-rc-pitch-vs-click-pace`
- **Stage:** Stage 3 (within-whale baseline locomotor posture vs. echolocation click pace; zero listener claim)
- **Source:** Pinned `S299R` supplement CSV verified by SHA-256 at runtime (never committed to Git):
  - `s299r_supplement.csv`: SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`
- **Question:** In strictly pre-exposure baseline regular-click (`RC`) trains off northern Norway (`S299R`), does mean body pitch (`pitch_mean`, radians; negative = nose-down, positive = nose-up) independently predict click pace (`ln(ICI_med)`) after controlling for depth (`depth_km`), vertical speed (`vspeed_mean`), dynamic body acceleration (`odba_rms`), and train duration (`ln(duration)`)?
- **Closest prior result & distinguishing observation:** Closest to `T-2943` (within-dive descent depth-pace coupling in `S429C`) and `T-2972` (ascent vs. descent click jitter in `S429C`), using the independent Norwegian DTAG dataset `S299R`; fitting a within-cluster partial regression of `ln(ICI_med)` on `pitch_mean` given `depth_km`, `vspeed_mean`, `odba_rms`, and `ln(duration)` distinguishes direct posture-linked acoustic-beam / search-range control from simple depth or vertical-speed confounding.

## 1. Deduplication, Pre-Exposure Cut, and Clustering (Frozen)

1. Deduplicate `(ind, sfromtot)` keeping the first occurrence.
2. For each tag `ind`, find `t_sonar = min(sfromtot)` over rows with `ExposureType in {'CAS', 'HPS', 'MPS'}` (if any), and retain strictly pre-exposure rows (`sfromtot < t_sonar`).
3. Retain rows with `Focal == 'TRUE'`, `ExposureType == 'BP'`, `label == 'RC'`, finite `ICI_med > 0`, `duration > 0`, and finite `depth_first`, `depth_last`, `pitch_mean`, `vspeed_mean`, `odba_rms`.
4. Define `depth_mean = 0.5 * (depth_first + depth_last)` and `depth_km = depth_mean / 1000.0`.
5. Group concurrent same-day deployments into day-clusters by `ind[:8]`, retaining clusters with `>= 20` qualifying trains (`>= 15` for `G1`).

## 2. Test Statistic, Inference, and Guards (Frozen)

1. **Primary (`P1`):** Within each qualifying day-cluster, fit OLS `ln(ICI_med) ~ 1 + pitch_mean + depth_km + vspeed_mean + odba_rms + ln(duration)` and extract the partial slope `b_pitch` (change in `ln(ICI_med)` per radian of pitch). Compute the equal-cluster mean `b_cluster`.
2. **Inference (seed `20261224`):**
   - Exact `2^K` two-sided cluster sign-flip `p_cluster`.
   - `500`-shift circular-shift `p_shift` (within each cluster sorted by `(ind, sfromtot)`, circularly shift `ln(ICI_med)` by a random offset in `1..n-1`, refit OLS, average across clusters, two-sided `(ge + 1) / 501`).
   - 95% cluster-bootstrap CI (`2,000` resamples, linear quantiles).
3. **Guards:**
   - **`G1` (deep foraging `depth_mean >= 200 m`):** Same partial OLS restricted to `depth_mean >= 200.0 m` (`>= 15` trains/cluster).
   - **`G2` (bivariate OLS):** `ln(ICI_med) ~ 1 + pitch_mean` without covariates.
   - **`G3` (all-`BP` rows):** Same partial OLS on deduplicated `Focal == 'TRUE'`, `ExposureType == 'BP'`, `label == 'RC'` without the `sfromtot < t_sonar` cut.
4. **Verification:** `--self-test` (null synthetic -> `p_cluster > 0.10`; true positive slope `+0.25` -> `b_cluster > 0.18`, `p_cluster < 0.01`; depth-confounded pitch with zero true partial slope -> `|b_cluster| < 0.05`, `p_cluster > 0.10`) + independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verifying cluster/row counts and `b_cluster` across `P1`, `G1`, `G2`, and `G3` to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated on Primary `P1`)

- **`PITCH_COUPLED_PACE`:** `|b_cluster| >= 0.05`, `p_cluster <= 0.025`, `p_shift <= 0.025`, AND persists (same sign, `p_cluster <= 0.05`) under `G1` (`depth_mean >= 200 m`).
- **`NOT_SUPPORTED`:** `p_cluster > 0.05` OR `p_shift > 0.05` OR `|b_cluster| < 0.02`.
- **`INCONCLUSIVE`:** Otherwise.
