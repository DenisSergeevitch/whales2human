# Frozen Plan · Interior vs. Edge Relative Timing Variability Inside Sperm Whale Codas Across Three Oceans (`S02`, `S782M`, `S01`, plus overlapping `S19A`)

- **Branch:** `research/cross-ocean-coda-interior-vs-edge-var`
- **Stage:** Stage 2 (within-coda relative interval variability at interior vs. onset/offset positions across 3 independent oceans + overlapping single-wearer focal view; zero listener claim)
- **Sources:** Pinned CSVs verified by SHA-256 at runtime (never committed to Git):
  - `pacific_coda_data.csv` (`S02`): SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`
  - `med.csv` (`S782M`, `codacontam == 'clean'`): SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`
  - `DominicaCodas.csv` (`S01`): SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`
  - `S19A.csv` (`S19A`, overlapping Dominica single-wearer focal view, never double-counted with `S01`): SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
- **Question:** Within same-day, same-group, same-type coda cells (`n >= 10` codas, `m = nclicks - 1 >= 4` strictly positive ICIs), are **interior** inter-click intervals (`k = 2 .. m-1`) systematically less variable (`v_c < 0`) or more variable (`v_c > 0`) than **edge** intervals (`k = 1` and `k = m`), as measured by `v_c = ln(mean_interior(SD(ln ICI_k)) / mean_edge(SD(ln ICI_k)))` (`ddof = 1`)?
- **Closest prior result & distinguishing observation:** Closest to `T-2955` (adjacent-interval correlation across the same 3 oceans + overlapping `S19A`); comparing interior vs. edge log-ICI standard deviations within `(date, group, coda_type, m)` cells — and guarding with `G2` (`even` codas only) and `G1` (`min_ICI > 50 ms`) — distinguishes boundary-position motor-timing looseness (higher onset/offset jitter, `v_c < 0`) from uniform click-to-click variability (`v_c ~ 0`) or gap-length noise-floor confounding.

## 1. Cell Construction and Hygiene (Frozen)

1. **Independent primary oceans (3):**
   - `S02` (Pacific): `(date, grpvar, coda_type, m)`, require non-empty `date`, `grpvar`, `coda_type` (excluding `#N/A`), `m = nclicks - 1 >= 4`, all `ICI1..ICIm > 0`.
   - `S782M` (Mediterranean): filter `codacontam == 'clean'`; cell `(date, grpvar, codatype, m)`, `m >= 4`, all `ICI1..ICIm > 0`.
   - `S01` (Dominica): parse `Date` accepting both `DD/MM/YYYY` and `DD-MM-YYYY` to `YYYY-MM-DD`; cell `(date, Unit, CodaType, m)`, `m >= 4`, all `ICI1..ICIm > 0`.
2. **Overlapping single-wearer check (`S19A`, never pooled with `S01`):**
   - Retain `Focal in ('1', '1.0')`; assign each `Tag` its modal calendar date from `S01` via `codaNUM2018` (falling back to parsed `Date`); exclude BOTH copies of any cross-tag duplicate within `(date, m)` whose `max_k |ICI_k(a) - ICI_k(b)| <= 0.002 s`; cell `(date, Tag, guy_coda_type, m)`, `m >= 4`, all `ICI1..ICIm > 0`.
3. Retain cells with `n >= 10` codas and strictly positive interior and edge mean scales.

## 2. Test Statistic, Inference, and Guards (Frozen)

1. **Primary (`P1`):** Within each qualifying cell, compute `sd_k = SD(ln ICI_k)` (`ddof = 1`) for `k = 1..m`, `sd_int = mean(sd_2 .. sd_{m-1})`, `sd_edge = 0.5 * (sd_1 + sd_m)`, and `v_c = ln(sd_int / sd_edge)`. Average `v_c` across qualifying cells within each calendar `date` (`v_day`), then take the **equal-day mean `v_mean`** per dataset.
2. **Inference (seed `20261224`):** Two-sided day sign-flip `p_day` (`10,000` flips) and 95% day-bootstrap CI (`2,000` resamples, linear quantiles).
3. **Guards:**
   - **`G1` (`min_ICI > 50 ms`):** Exclude any coda with `min_k(ICI_k) <= 0.050 s` before cell filtering (`n >= 10`).
   - **`G2` (`even` codas only):** Restrict to cells where `max_k(mean_ICI_k) / min_k(mean_ICI_k) <= 1.5` (eliminating uneven-gap noise floors).
   - **`G3` (`uneven` codas only):** Restrict to cells where `max_k(mean_ICI_k) / min_k(mean_ICI_k) > 1.5`.
   - **`G4` (`IQR` scale):** Replace `SD(ln ICI_k)` with `IQR(ln ICI_k) = Q75 - Q25` (linear quantiles; require positive interior and edge mean IQRs).
4. **Verification:** `--self-test` (uniform log-ICI noise -> `p_day > 0.10`; 2x noisier edges -> `v_mean < -0.5`, `p_day < 0.01`; 2x noisier interior -> `v_mean > 0.5`, `p_day < 0.01`) + independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verifying day/cell/coda counts and `v_mean` across all 4 tables and `P1`, `G1`, `G2`, `G3`, `G4` to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated on the 3 Independent Oceans `S02`, `S782M`, `S01`)

- **`INTERIOR_EDGE_VAR_ASYMMETRIC`:** `|v_mean| >= 0.05` and `p_day <= 0.01` with the same sign in all `3/3` independent oceans (`S02`, `S782M`, `S01`), AND persists (same sign, `p_day <= 0.05` in `>= 2/3` oceans) under both `G1` (`min_ICI > 50 ms`) and `G2` (`even` codas).
- **`NOT_SUPPORTED`:** `p_day > 0.05` OR `|v_mean| < 0.02` in `>= 2/3` independent oceans.
- **`INCONCLUSIVE`:** Otherwise.
