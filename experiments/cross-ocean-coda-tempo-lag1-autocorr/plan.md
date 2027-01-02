# Frozen Plan · Lag-1 Coda Tempo Autocorrelation (Raw and Linear-Detrended) Across Three Oceans (`S02`, `S782M`, `S01`, plus chronological single-wearer `S19A`)

- **Branch:** `research/cross-ocean-coda-tempo-lag1-autocorr`
- **Stage:** Stage 2 (within-cell consecutive coda tempo persistence across 3 independent oceans + chronological single-wearer `S19A`; zero listener claim)
- **Sources:** Pinned CSVs verified by SHA-256 at runtime (never committed to Git):
  - `pacific_coda_data.csv` (`S02`): SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`
  - `med.csv` (`S782M`, `codacontam == 'clean'`): SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`
  - `DominicaCodas.csv` (`S01`): SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`
  - `S19A.csv` (`S19A`, overlapping Dominica single-wearer chronological focal view, never double-counted with `S01`): SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
- **Question:** Within same-day, same-group, same-type coda cells (`n >= 10` codas, `m = nclicks - 1 >= 2`), does coda tempo (`ln(Duration)`, where `Duration = sum(ICI_1..ICI_m)`) exhibit positive lag-1 autocorrelation (`adj_raw = r_1 + 1/n > 0`) between consecutive same-type codas, and does that neighbor-to-neighbor tempo persistence survive **within-cell linear detrending** (`G1`)?
- **Closest prior result & distinguishing observation:** Closest to `T-2955` (within-coda adjacent-interval coupling) and `T-2983` (interior vs. edge variability) across the same 3 oceans + overlapping `S19A`; measuring consecutive-coda lag-1 autocorrelation of `ln(Duration)` before and after within-cell linear detrending (`G1`) distinguishes genuine local coda-to-coda tempo memory (present even in single-wearer chronological `S19A`) from slow bout-level tempo drift or multi-whale ordering artifacts.

## 1. Cell Construction, Ordering, and Hygiene (Frozen)

1. **Independent primary oceans (3):**
   - `S02` (Pacific): `(date, grpvar, coda_type, m)`, `m >= 2`, all `ICI1..ICIm > 0`, ordered by file order (explicitly noting that `S02` file order is not guaranteed strictly wall-clock chronological).
   - `S782M` (Mediterranean): filter `codacontam == 'clean'`; `(date, grpvar, codatype, m)`, `m >= 2`, all `ICI1..ICIm > 0`, ordered by `(file, codanum, file_order)` (explicitly noting catalogue/file order).
   - `S01` (Dominica): parse `Date` (`DD/MM/YYYY` and `DD-MM-YYYY`); `(date, Unit, CodaType, m)`, `m >= 2`, all `ICI1..ICIm > 0`, ordered by `codaNUM2018` (recording sequence order).
2. **Overlapping chronological single-wearer check (`S19A`, never pooled with `S01`):**
   - Retain `Focal in ('1', '1.0')`; modal tag date from `S01` via `codaNUM2018` (fallback to parsed `Date`); exclude BOTH copies of cross-tag duplicates within `(date, m)` at `<= 0.002 s`; `(date, Tag, guy_coda_type, m)`, `m >= 2`, all `ICI1..ICIm > 0`, ordered strictly by ascending `TsTo` (true single-whale chronological order).
3. Retain cells with `n >= 10` codas and strictly positive variance of `ln(Duration)`.

## 2. Test Statistic, Inference, and Guards (Frozen)

1. **Primary (`P1`):** Within each qualifying cell, let `x_t = ln(sum(ICI_1..ICI_m))` (`t = 0..n-1`), `mu = mean(x)`, and compute the finite-sample lag-1 autocorrelation `r_1 = sum_{t=0..n-2} (x_t - mu)(x_{t+1} - mu) / sum_{t=0..n-1} (x_t - mu)^2`. Because `E_perm[r_1] = -1/n` exactly under random permutation of any length-`n` series, define the exact bias-corrected statistic `adj_raw = r_1 + 1/n`. Average `adj_raw` across qualifying cells within each calendar `date`, then take the **equal-day mean `r_mean`** per dataset.
2. **Inference (seed `20261224`):** Two-sided day sign-flip `p_day` (`10,000` flips) and 95% day-bootstrap CI (`2,000` resamples, linear quantiles).
3. **Guards:**
   - **`G1` (linear-detrended):** Regress `x_t` on `t = 0..n-1` within each cell, compute `r_1(e)` on residuals `e = x - x_hat`, and report both `adj_det = r_1(e) + 1/n` (verified by `check.py`) and empirical 200-permutation-centered `adj_det_perm = r_1(e) - mean_200(r_1(detrend(perm(x))))` in `score.py`.
   - **`G2` (`min_ICI > 50 ms`):** Exclude codas with `min_k(ICI_k) <= 0.050 s` before cell filtering.
   - **`G3` (`even` codas only):** Cells with `max_k(mean_ICI_k) / min_k(mean_ICI_k) <= 1.5`.
   - **`G4` (`uneven` codas only):** Cells with `max_k(mean_ICI_k) / min_k(mean_ICI_k) > 1.5`.
4. **Verification:** `--self-test` (i.i.d. sequence -> `|r_mean| < 0.03`, `p_day > 0.10`; AR(1) `phi = 0.5` -> `r_mean > 0.35`, `p_day < 0.01`, AND survives linear detrending `G1 > 0.25`; pure linear drift + i.i.d. noise -> `P1 > 0.30` but `G1` collapses to `|adj_det_perm| < 0.05`) + independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verifying counts and `r_mean` across all 4 tables and `P1`, `G1` (`adj_det`), `G2`, `G3`, `G4` to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated on the 3 Independent Oceans `S02`, `S782M`, `S01`)

- **`CROSS_OCEAN_TEMPO_PERSISTENT`:** `r_mean >= 0.05` and `p_day <= 0.01` in all `3/3` independent oceans (`S02`, `S782M`, `S01`), AND persists (`> 0`, `p_day <= 0.05` in `>= 2/3` independent oceans) under both `G1` (linear-detrended `adj_det_perm`) and `G2` (`min_ICI > 50 ms`).
- **`NOT_SUPPORTED`:** `p_day > 0.05` OR `r_mean < 0.02` in `>= 2/3` independent oceans.
- **`INCONCLUSIVE`:** Otherwise.
