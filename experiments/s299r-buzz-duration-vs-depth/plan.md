# Frozen Plan · Does Feeding-Buzz Duration Scale with Capture Depth on Norwegian Baseline Tags? (`S299R`)

- **Branch:** `research/s299r-buzz-duration-vs-depth`
- **Stage:** Stage 3 (single-whale depth-stratified foraging chase duration on Norway baseline tags; zero listener claim)
- **Source:** Pinned `S299R` supplement CSV verified by SHA-256 at runtime (never committed to Git):
  - `s299r_supplement.csv`: SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`
- **Question:** Within strictly pre-exposure Norwegian sperm whale foraging dives on `S299R`, does feeding-buzz duration (`ln duration`) scale systematically with capture depth (`depth_km = depth_first / 1000.0`) within day-clusters (`slope(ln duration ~ depth_km)`), and does any scaling persist in deep foraging (`depth_first >= 200 m`), under Spearman rank correlation, and across all-`BP` rows?

## 1. Data Hygiene and Buzz Selection (Frozen)

1. Deduplicate exact `(ind, sfromtot)` pairs, keeping the first occurrence in file order.
2. For each tag `ind`, compute `t_sonar = min(sfromtot)` over rows with `ExposureType in {'CAS', 'HPS', 'MPS'}` (`+inf` if none).
3. Retain strictly pre-exposure baseline buzz rows satisfying `label == 'BUZZ'`, `ExposureType == 'BP'`, `Focal == 'TRUE'`, `sfromtot < t_sonar`, finite `duration > 0`, and finite `depth_first >= 0`.
4. Sort each tag's retained buzzes by ascending `sfromtot`. Group into day-clusters `cluster = ind[:8]`, retaining clusters with `>= 10` qualifying buzzes and `SD(depth_km) > 1e-6`.

## 2. Test Statistic, Inference, and Guards (Frozen)

1. **Primary (`P1`):** Within each qualifying day-cluster `c`, compute OLS `b_c = slope(ln(duration) ~ depth_km)`. Aggregate to **equal-cluster mean `b_bar`**.
2. **Inference (seed `20261224`):**
   - Exact `2^K` two-sided cluster sign-flip `p_cluster`.
   - `500`-shift within-tag circular-shift null (`p_shift`, two-sided `(1 + count(|b_sh| >= |b_bar|)) / 501`), circularly shifting `ln(duration)` against `depth_km` inside each tag's time-ordered buzz sequence (`n_tag >= 2`, random shift in `1..n_tag-1`).
   - 95% cluster-bootstrap CI (`2,000` resamples, linear quantiles).
3. **Guards:**
   - **`G1` (deep foraging `depth_first >= 200.0 m`):** Filter to `depth_first >= 200.0 m` (still requiring `>= 10` buzzes per cluster).
   - **`G2` (Spearman rank `rho`):** Within-cluster Spearman `rho(depth_km, ln(duration))` (inputs rounded to `1e-12` for tie invariance).
   - **`G3` (all `BP` rows):** Remove `sfromtot < t_sonar` cut (retaining `(ind, sfromtot)` deduplication).
4. **Verification:** `--self-test` (independent AR(1) depth & buzz duration -> `p_shift > 0.10`; planted `+0.50 / km` -> recovers `~+0.50`, `p_shift < 0.01`) + independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verifying counts, `b_bar`, and exact `p_cluster` across `P1`, `G1`, `G2`, and `G3` to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated on Primary `P1`)

- **`BUZZ_DUR_DEPTH_COUPLED`:** `|b_bar| >= 0.15` `ln s / km`, `p_cluster <= 0.01`, `p_shift <= 0.01`, AND persists (same sign, `p_cluster <= 0.025`, `p_shift <= 0.025`) under `G1` (`depth_first >= 200 m`).
- **`NOT_SUPPORTED`:** `p_cluster > 0.05` OR `p_shift > 0.05` OR `|b_bar| < 0.05`.
- **`INCONCLUSIVE`:** Otherwise.
