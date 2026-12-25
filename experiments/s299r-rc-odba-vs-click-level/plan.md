# Frozen Plan · Locomotor Effort (ODBA) vs. Regular Click Level After Controlling for Depth, Vertical Speed, Pitch, and Click Pace (`S299R`)

- **Branch:** `research/s299r-rc-odba-vs-click-level`
- **Stage:** Stage 3 (within-whale baseline locomotor effort vs. acoustic click level; zero listener claim)
- **Source:** Pinned `S299R` supplement CSV verified by SHA-256 at runtime (never committed to Git):
  - `s299r_supplement.csv`: SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`
- **Question:** In strictly pre-exposure baseline unclipped regular-click (`RC`) trains (`zpeak0 < 187.9 dB`) off northern Norway (`S299R`), does locomotor effort (`ln(odba_rms)`) independently predict tag-recorded click level (`zpeak0`, dB) after controlling for depth (`depth_km`), vertical speed (`vspeed_mean`), body pitch (`pitch_mean`), and click pace (`ln(ICI_med)`)?
- **Closest prior result & distinguishing observation:** Closest to `T-2979` (body pitch vs. click pace on the same `S299R` strictly pre-exposure baseline); fitting a within-cluster partial regression of unclipped `zpeak0` on `ln(odba_rms)` given depth, vertical speed, pitch, and click pace (with stroke rate `fluken / duration` as `G2`) distinguishes active locomotor-acoustic coupling (or Lombard flow-noise compensation) from depth/pace confounding or tag clipping saturation.

## 1. Deduplication, Pre-Exposure Cut, Unclipped Filter, and Clustering (Frozen)

1. Deduplicate `(ind, sfromtot)` keeping the first occurrence.
2. For each tag `ind`, find `t_sonar = min(sfromtot)` over rows with `ExposureType in {'CAS', 'HPS', 'MPS'}` (if any), and retain strictly pre-exposure rows (`sfromtot < t_sonar`).
3. Retain rows with `Focal == 'TRUE'`, `ExposureType == 'BP'`, `label == 'RC'`, finite `zpeak0 < 187.9` (excluding clipped clicks), finite `odba_rms > 0`, `ICI_med > 0`, `depth_first`, `depth_last`, `vspeed_mean`, `pitch_mean`.
4. Define `depth_mean = 0.5 * (depth_first + depth_last)` and `depth_km = depth_mean / 1000.0`.
5. Group concurrent same-day deployments into day-clusters by `ind[:8]`, retaining clusters with `>= 20` qualifying trains (`>= 15` for `G1`).

## 2. Test Statistic, Inference, and Guards (Frozen)

1. **Primary (`P1`):** Within each qualifying day-cluster, fit OLS `zpeak0 ~ 1 + ln(odba_rms) + depth_km + vspeed_mean + pitch_mean + ln(ICI_med)` and extract the partial slope `b_odba` (dB per unit `ln(odba_rms)`). Compute the equal-cluster mean `b_cluster`.
2. **Inference (seed `20261224`):**
   - Exact `2^K` two-sided cluster sign-flip `p_cluster`.
   - `500`-shift circular-shift `p_shift` (within each cluster sorted by `(ind, sfromtot)`, circularly shift `zpeak0` by a random offset in `1..n-1`, refit OLS, average across clusters, two-sided `(ge + 1) / 501`).
   - 95% cluster-bootstrap CI (`2,000` resamples, linear quantiles).
3. **Guards:**
   - **`G1` (deep foraging `depth_mean >= 200 m`):** Same partial OLS restricted to `depth_mean >= 200.0 m` (`>= 15` trains/cluster).
   - **`G2` (stroke rate `fluken / duration`):** Replace `ln(odba_rms)` with `stroke_rate = fluken / duration` (requiring finite `fluken >= 0`, `duration > 0`).
   - **`G3` (including clipped rows):** Same partial OLS without the `zpeak0 < 187.9` cap.
   - **`G4` (all-`BP` unclipped):** Same partial OLS on all deduplicated unclipped `BP` rows (without the `sfromtot < t_sonar` cut).
4. **Verification:** `--self-test` (null synthetic -> `p_cluster > 0.10`; true `+2.0 dB` slope -> `b_cluster > 1.5`, `p_cluster < 0.01`; depth-confounded ODBA with zero true partial slope -> `|b_cluster| < 0.5`, `p_cluster > 0.10`) + independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verifying cluster/row counts and `b_cluster` across `P1`, `G1`, `G2`, `G3`, and `G4` to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated on Primary `P1`)

- **`LOCOMOTOR_COUPLED_LEVEL`:** `|b_cluster| >= 0.50 dB`, `p_cluster <= 0.025`, `p_shift <= 0.025`, AND persists (same sign, `p_cluster <= 0.05`) under `G1` (`depth_mean >= 200 m`).
- **`NOT_SUPPORTED`:** `p_cluster > 0.05` OR `p_shift > 0.05` OR `|b_cluster| < 0.25 dB`.
- **`INCONCLUSIVE`:** Otherwise.
