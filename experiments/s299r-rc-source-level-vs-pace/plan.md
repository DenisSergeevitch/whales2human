# Frozen Plan · Does Regular Search-Click Level Scale with Click Interval Beyond 3D Kinematics? (`S299R`)

- **Branch:** `research/s299r-rc-source-level-vs-pace`
- **Stage:** Stage 3 (single-whale echolocation range-compensation coupling between click level and click interval on Norway baseline tags; zero listener claim)
- **Source:** Pinned `S299R` supplement CSV verified by SHA-256 at runtime (never committed to Git):
  - `s299r_supplement.csv`: SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`
- **Question:** Within strictly pre-exposure, unclipped (`zpeak0 < 187.9 dB`) regular search trains (`RC`) on `S299R`, do sperm whales emit systematically **louder (`+`) or quieter (`−`) clicks when clicking slower** (`partial OLS slope(zpeak0 ~ ln(ICI_med) | depth_km, vspeed_mean, pitch_mean, odba_rms)`) within day-clusters, and does this coupling persist in deep foraging (`depth_mean >= 200 m`), without kinematic covariates, and when clipped trains are retained?

## 1. Data Hygiene and Train Selection (Frozen)

1. Deduplicate exact `(ind, sfromtot)` pairs, keeping the first occurrence in file order.
2. For each tag `ind`, compute `t_sonar = min(sfromtot)` over rows with `ExposureType in {'CAS', 'HPS', 'MPS'}` (`+inf` if none).
3. Retain strictly pre-exposure baseline regular search trains (`P1`) satisfying:
   - `label == 'RC'`, `ExposureType == 'BP'`, `Focal == 'TRUE'`, `sfromtot < t_sonar`.
   - Finite `zpeak0 < 187.9` (excluding the DTAG saturation/clipping ceiling identified in open PR [#2743](https://github.com/DenisSergeevitch/whales2human/pull/2743), still open).
   - Finite `ICI_med > 0`, `depth_first`, `depth_last`, `vspeed_mean`, `pitch_mean`, `odba_rms`.
4. Define `depth_mean = 0.5 * (depth_first + depth_last)`, `depth_km = depth_mean / 1000.0`, and `ln_ici = ln(ICI_med)`.
5. Sort each tag's retained trains by ascending `sfromtot`. Group into day-clusters `cluster = ind[:8]`, retaining clusters with `>= 20` qualifying trains.

## 2. Test Statistic, Inference, and Guards (Frozen)

1. **Primary (`P1`):** Within each qualifying day-cluster `c`, fit OLS `zpeak0 ~ 1 + ln_ici + depth_km + vspeed_mean + pitch_mean + odba_rms` and extract the partial slope `b_c` on `ln_ici` (units: `dB per ln-unit ICI`; `+` = louder when slower). Aggregate to **equal-cluster mean `b_bar`**.
2. **Inference (seed `20261224`):**
   - Exact `2^K` two-sided cluster sign-flip `p_cluster`.
   - `500`-shift within-tag circular-shift null (`p_shift`, two-sided `(1 + count(|b_sh| >= |b_bar|)) / 501`), circularly shifting `zpeak0` against all predictors inside each tag's time-ordered `RC` sequence (`n_tag >= 2`, random shift in `1..n_tag-1`).
   - 95% cluster-bootstrap CI (`2,000` resamples, linear quantiles).
3. **Guards:**
   - **`G1` (deep foraging `depth_mean >= 200.0 m`):** Filter to `depth_mean >= 200.0 m` (`>= 20` trains per cluster).
   - **`G2` (bivariate OLS):** Unadjusted `zpeak0 ~ 1 + ln_ici` (no kinematic covariates).
   - **`G3` (unrestricted `zpeak0`):** Retain clipped rows (`zpeak0 >= 187.9 dB`).
   - **`G4` (all `BP` rows, unclipped):** Remove `sfromtot < t_sonar` cut, keeping `zpeak0 < 187.9`.
4. **Verification:** `--self-test` (independent AR(1) `zpeak0` & `ln_ici` -> `p_shift > 0.10`; planted `+5.0 dB / ln-ICI` -> recovers `~+5.0`, `p_shift < 0.01`) + independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verifying counts, `b_bar`, and exact `p_cluster` across `P1`, `G1`, `G2`, `G3`, and `G4` to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated on Primary `P1`)

- **`LEVEL_PACE_COUPLED`:** `|b_bar| >= 1.0` dB per ln-unit ICI, `p_cluster <= 0.01`, `p_shift <= 0.01`, AND persists (same sign, `p_cluster <= 0.025`, `p_shift <= 0.025`) under both `G1` (`depth >= 200 m`) and `G3` (including clipped rows).
- **`NOT_SUPPORTED`:** `p_cluster > 0.05` OR `p_shift > 0.05` OR `|b_bar| < 0.5`.
- **`INCONCLUSIVE`:** Otherwise.
