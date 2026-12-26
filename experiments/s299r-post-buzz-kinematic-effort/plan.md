# Frozen Plan · Post-Buzz Locomotor Effort in Regular Search Trains (`S299R` Strictly Pre-Exposure Baseline)

- **Branch:** `research/s299r-post-buzz-kinematic-effort`
- **Stage:** Stage 3 (within-whale locomotor recovery after feeding buzzes; zero listener claim)
- **Source:** [S299R](../../SOURCES.md#s299r-regular-search-trains) (`s299r_supplement.csv` / `Supplement_data.csv`, Isojunno et al. 2021), SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d` (kept outside Git, verified at runtime). Reuses the 15 Norway tags / 12 day-clusters from [T-2472](../../theories/current/s299r-search-to-buzz.md) and [T-2674](../../theories/failed/s299r-post-buzz-recovery.md) on locomotor targets (`ln(odba_rms)` and fluking rate `fluken / duration`).
- **Question:** Does completing a feeding buzz (`prevLabel == 'BUZZ'` vs `prevLabel == 'RC'`) systematically alter the whale's **locomotor effort** (`ln(odba_rms)` and fluking rate `fluken / duration`, strokes/s) during the **next** regular search train beyond depth (`depth_first`), pitch (`pitch_first`), vertical speed (`vspeed_mean`), click pace (`ln ICI_med`), train duration (`ln duration`), and preceding pause duration (`ln(prev_gap + 1)`)?

## 1. Eligibility, Deduplication, and Features (Frozen)

1. For each tag (`ind`), find `first_sonar = min(sfromtot)` across all rows with `ExposureType in {'CAS', 'HPS', 'MPS'}` (`+inf` if none). Retain **only** strictly pre-exposure baseline rows with `ExposureType == 'BP'` and `sfromtot < first_sonar`.
2. Sort within each tag by ascending `sfromtot` and deduplicate exact duplicate `(ind, sfromtot)` pairs (keeping the first occurrence in file order).
3. For each row `i` with `label == 'RC'` whose immediately preceding retained row `i-1` in the same tag has `prevLabel in {'BUZZ', 'RC'}`:
   - Define `prev_gap = sfromtot[i] - (sfromtot[i-1] + duration[i-1])`.
   - Require `0.0 <= prev_gap <= 300.0 s`, finite `depth_first`, `pitch_first`, `vspeed_mean`, `odba_rms > 0`, `fluken >= 0`, `duration > 0`, and `0.20 <= ICI_med <= 2.50 s`.
4. **Day-clusters:** Group tags sharing `ind[:8]`, requiring `>= 10` eligible trains per day-cluster.
5. **Models (LODCO L2-regularized ridge, `lambda = 1.0`, unpenalized intercept, fold-internal z-scoring with `ddof = 1`):**
   - **`M0` (baseline):** `[depth_first, pitch_first, vspeed_mean, ln(ICI_med), ln(duration), ln(prev_gap + 1.0)]`.
   - **`M1` (primary):** `M0 + [is_post_buzz]` (`1.0` if `prevLabel == 'BUZZ'`, `0.0` if `'RC'`).
6. **Targets:**
   - **Primary (`P1`):** `Y1 = ln(odba_rms)` (log overall dynamic body acceleration).
   - **Secondary (`S1`):** `Y2 = fluken / duration` (fluke-stroke rate, Hz).

## 2. Evaluation, Placebos, Guards, and Verification (Frozen)

1. **Metric:** Equal-day-cluster mean relative MSE reduction `rel_gain = 100 * (MSE(M0) - MSE(M1)) / MSE(M0)` (`%`), plus pooled `rel_gain`, raw `dMSE`, positive-cluster count, and mean `beta_raw`.
2. **Inference (seed `20261224`):**
   - Exact two-sided day-cluster sign-flip `p_cluster` (`2^C` flips on per-cluster `dMSE`).
   - 95% day-cluster bootstrap CI (`2,000` resamples, linear quantiles) on `rel_gain`.
   - `500`-shift within-tag circular-shift null (`p_shift`).
3. **Placebo & Guards (evaluated on `P1: ln(odba_rms)`):**
   - **Strictly-future placebo (`nextLabel == 'BUZZ'` vs `'RC'`):** Tests whether `ln(odba_rms)` reflects general foraging-patch state rather than post-buzz recovery.
   - **Guard `G1`:** `prev_gap <= 60.0 s`.
   - **Guard `G2`:** `depth_first >= 200.0 m`.
4. **Verification:** `--self-test` (noise cue gives `rel_gain <= 0.5%`, planted `+0.30` post-buzz shift gives `rel_gain > +5%` and `p_shift < 0.02`) + independent pure-Python stdlib `check.py` (Gaussian elimination, zero `numpy`/`scipy`) verifying all counts and LODCO MSEs to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated on `P1: ln(odba_rms)`)

- **`SUPPORTED_POST_BUZZ_EFFORT`:** Equal-cluster `rel_gain >= +1.0%`, `p_cluster <= 0.01`, `p_shift <= 0.01`, positive on `>= 75%` of day-clusters, AND persists (`rel_gain > 0`) in BOTH `G1` (`prev_gap <= 60 s`) and `G2` (`depth >= 200 m`).
- **`NOT_SUPPORTED`:** `rel_gain <= 0%` OR `p_cluster > 0.05` OR `p_shift > 0.05`.
- **`INCONCLUSIVE`:** Otherwise.
