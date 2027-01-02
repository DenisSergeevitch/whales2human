# Frozen Plan · First-Interval vs. Final-Interval Excess Timing Variability Inside Regular (`Even`) Codas (`S02`, `S01`, plus `S782M` and overlapping `S19A`)

- **Branch:** `research/cross-ocean-even-coda-first-vs-last-var`
- **Stage:** Stage 2 (within-coda onset vs. offset relative timing variability in regular/`even` codas on reused recordings; zero listener claim)
- **Sources:** Pinned CSVs verified by SHA-256 at runtime (never committed to Git; `DominicaCodas.csv` opened with `utf-8-sig` with non-empty `codaNUM2018` lookup check):
  - `pacific_coda_data.csv` (`S02`): SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`
  - `DominicaCodas.csv` (`S01`): SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`
  - `med.csv` (`S782M`, `codacontam == 'clean'`, low-N secondary): SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`
  - `S19A.csv` (`S19A`, overlapping Dominica single-wearer focal check, never double-counted with `S01`): SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
- **Question:** Restricted a priori to regular/`even` codas (`m = nclicks - 1 >= 4`, cell-mean `max_k(ICI_k) / min_k(ICI_k) <= 1.5`, `n >= 10` codas/cell), is the excess edge timing variability seen as an exploratory lead in `T-2983` carried by the **first interval** (`v_first = ln(SD(ln ICI_1) / mean_int(SD(ln ICI_k)))`), the **final interval** (`v_last = ln(SD(ln ICI_m) / mean_int(SD(ln ICI_k)))`), or both, and does final variability exceed initial variability (`v_diff = ln(SD(ln ICI_m) / SD(ln ICI_1))`)?
- **Closest prior result & distinguishing observation:** Directly follows up `T-2983` (which found pooled all-coda interior vs. edge variability null in `S02`/`S782M` but an exploratory negative lead on `even` codas across all 4 tables, reusing the same pinned recordings); decomposing `k = 1` vs. `k = m` separately on `even` codas distinguishes symmetric boundary looseness (`v_first > 0` and `v_last > 0`) from pure final-interval deceleration jitter (`v_last > 0`, `v_first ~ 0`) or onset-initiation jitter (`v_first > 0`, `v_last ~ 0`).

## 1. Cell Construction and Hygiene (Frozen)

1. Retain codas with `m = nclicks - 1 >= 4` and all `ICI1..ICIm > 0` (`S782M` filtered to `codacontam == 'clean'`; `S01` parsed with `utf-8-sig` accepting `DD/MM/YYYY` and `DD-MM-YYYY`; `S19A` `Focal in ('1','1.0')`, modal tag date via `S01` `codaNUM2018` with non-empty map assertion, excluding BOTH copies of cross-tag duplicates within `(date, m)` at `<= 0.002 s`).
2. Group into `(date, group, coda_type, m)` cells (`n >= 10` codas) and retain **regular/`even`** cells satisfying `max_k(mean(ICI_k)) / min_k(mean(ICI_k)) <= 1.5`.
3. Require strictly positive `sd_1`, `sd_m`, and `sd_int = mean(sd_2 .. sd_{m-1})` (`ddof = 1` on `ln ICI_k`).

## 2. Test Statistics, Inference, and Guards (Frozen)

1. **Primary (`P1`):** Within each qualifying `even` cell, compute:
   - `v_first = ln(sd_1 / sd_int)` (positive = first interval more variable than interior)
   - `v_last = ln(sd_m / sd_int)` (positive = final interval more variable than interior)
   - `v_diff = ln(sd_m / sd_1)` (positive = final interval more variable than first interval)
   Average each across cells within each calendar `date`, then take the **equal-day mean** per dataset.
2. **Inference (seed `20261224`):** Two-sided day sign-flip `p_day` (`10,000` flips) and 95% day-bootstrap CI (`2,000` resamples, linear quantiles).
3. **Guards:**
   - **`G1` (`min_ICI > 50 ms`):** Exclude codas with `min_k(ICI_k) <= 0.050 s` before cell filtering.
   - **`G2` (`IQR` scale):** Replace `SD(ln ICI_k)` with `IQR(ln ICI_k) = Q75 - Q25` (linear quantiles).
   - **`G3` (`m >= 5`):** Restrict to `>= 6`-click codas (`>= 3` interior intervals).
4. **Verification:** `--self-test` (uniform noise -> `p > 0.10`; 2x final noise -> `v_last > 0.5`, `v_diff > 0.5`, `|v_first| < 0.1`; 2x initial noise -> `v_first > 0.5`, `v_diff < -0.5`) + independent pure-Python stdlib `check.py` verifying counts and means across all 4 tables and `P1`/`G1`/`G2`/`G3` to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated on the Two Well-Powered Independent Oceans `S02` and `S01`)

- **`EVEN_EDGE_VAR_EXCESS`:** Either `v_last >= +0.08` (`p_day <= 0.01`) in BOTH `S02` and `S01` OR `v_first >= +0.08` (`p_day <= 0.01`) in BOTH `S02` and `S01`, AND that same edge persists (`> 0`, `p_day <= 0.025` in both `S02` and `S01`) under both `G1` (`min_ICI > 50 ms`) and `G2` (`IQR`).
- **`NOT_SUPPORTED`:** Neither `v_first` nor `v_last` reaches `>= +0.05` at `p_day <= 0.05` in both `S02` and `S01`.
- **`INCONCLUSIVE`:** Otherwise.
