# Frozen Plan · Phrase-Final Lengthening Inside Regular (`Even`) Sperm Whale Codas Across Three Oceans (`S02`, `S782M`, `S01`, plus overlapping `S19A`)

- **Branch:** `research/cross-ocean-coda-final-lengthening`
- **Stage:** Stage 2 (within-coda final-interval lengthening vs. shortening in regular/`even` codas on reused recordings; zero listener claim)
- **Sources:** Pinned CSVs verified by SHA-256 at runtime (never committed; `DominicaCodas.csv` opened with `utf-8-sig` + non-empty `codaNUM2018` lookup assertion):
  - `pacific_coda_data.csv` (`S02`): SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`
  - `med.csv` (`S782M`, `codacontam == 'clean'`): SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`
  - `DominicaCodas.csv` (`S01`): SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`
  - `S19A.csv` (`S19A`, overlapping Dominica single-wearer focal check, never double-counted with `S01`): SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
- **Question:** Inside regular/`even` sperm whale codas (`m = nclicks - 1 >= 3`, cell-mean `max_k(ICI_k) / min_k(ICI_k) <= 1.5`, `n >= 10` codas/cell), is the final inter-click interval `ICI_m` systematically **longer** (`L_c > 0`, phrase-final lengthening) or **shorter** (`L_c < 0`, final acceleration) than the preceding intervals `mean(ICI_1..ICI_{m-1})` across independent oceans?
- **Closest prior result & distinguishing observation:** Closest to `T-3507` (edge vs. interior variability in regular codas) and `T-2955` (adjacent-interval correlation) on the same reused recordings; testing the signed mean ratio `L_c = mean_coda(ln(ICI_m / mean(ICI_1..ICI_{m-1})))` directly distinguishes universal phrase-final lengthening (`L_c > 0`) or shortening (`L_c < 0`) from isochronous (`L_c ~ 0`) or ocean-specific regular-coda endings.

## 1. Cell Construction and Hygiene (Frozen)

1. Retain codas with `m = nclicks - 1 >= 3` and all `ICI1..ICIm > 0` (`S782M` `codacontam == 'clean'`; `S01` `utf-8-sig` accepting `DD/MM/YYYY` and `DD-MM-YYYY`; `S19A` `Focal in ('1','1.0')`, modal tag date via `S01` `codaNUM2018` with non-empty map assertion, excluding BOTH copies of cross-tag duplicates within `(date, m)` at `<= 0.002 s`).
2. Group into `(date, group, coda_type, m)` cells (`n >= 10` codas) and retain **regular/`even`** cells with `max_k(mean(ICI_k)) / min_k(mean(ICI_k)) <= 1.5`.

## 2. Test Statistic, Inference, and Guards (Frozen)

1. **Primary (`P1`):** For each coda, compute `L = ln(ICI_m / mean(ICI_1..ICI_{m-1}))`; average within each qualifying cell (`L_c`), average cells within each calendar `date` (`L_day`), and take the **equal-day mean `L_mean`** per dataset.
2. **Inference (seed `20261224`):** Two-sided day sign-flip `p_day` (`10,000` flips) and 95% day-bootstrap CI (`2,000` resamples, linear quantiles).
3. **Guards:**
   - **`G1` (`min_ICI > 50 ms`):** Exclude codas with `min_k(ICI_k) <= 0.050 s` before cell filtering.
   - **`G2` (`m >= 4`, vs. interior):** Restrict to `m >= 4` and compare `ICI_m` against interior intervals only `mean(ICI_2..ICI_{m-1})`.
   - **`G3` (last step `ICI_m / ICI_{m-1}`):** Compare `ICI_m` directly against the immediately preceding interval `ICI_{m-1}`.
4. **Verification:** `--self-test` (isochronous -> `p_day > 0.10`; +10% final lengthening -> `L_mean > 0.08`, `p_day < 0.01`; -10% final shortening -> `L_mean < -0.08`, `p_day < 0.01`) + independent pure-Python stdlib `check.py` verifying counts and `L_mean` across all 4 tables and `P1`/`G1`/`G2`/`G3` to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated on `S02`, `S782M`, `S01`)

- **`EVEN_FINAL_LENGTHENING_ASYMMETRIC`:** `|L_mean| >= 0.03` and `p_day <= 0.01` with the same sign in BOTH well-powered oceans (`S02` and `S01`) AND same sign in `S782M`, AND persists (same sign, `p_day <= 0.025` in both `S02` and `S01`) under both `G1` (`>50 ms`) and `G3` (last step `ICI_m / ICI_{m-1}`).
- **`NOT_SUPPORTED`:** `p_day > 0.05` OR `|L_mean| < 0.01` in `>= 2/3` independent oceans, OR opposite signs between `S02` and `S01`.
- **`INCONCLUSIVE`:** Otherwise.
