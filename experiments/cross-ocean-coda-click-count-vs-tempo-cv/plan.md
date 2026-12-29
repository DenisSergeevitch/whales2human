# Plan · Coda click count (`m`) vs. relative duration variability (`SD(ln Duration)`) across oceans (`S02`, `S782M`, `S01`, overlapping `S19A`)

- **Stage:** Stage 2 (descriptive acoustic structure of vocal repertoire; zero listener claim; reused recordings).
- **Closest prior results & shared recordings:** Extends `T-2931` (cross-ocean coda duration CV vs. tempo) and `T-3517` (cross-ocean coda log-duration skewness). Reuses the same three independent ocean coda catalogues (`S02` Pacific `pacific_coda_data.csv`, `S782M` Mediterranean `med.csv` `clean` rows, `S01` Dominica `DominicaCodas.csv` opened with `encoding="utf-8-sig"`) plus overlapping single-wearer `S19A` (`S19A.csv`, never double-counted with `S01`). Distinguishing observation: within the same recording day, do codas with more clicks (`m = nClicks - 1`) have **lower** relative duration variability `SD(ln(Duration))` (`rho < 0`, consistent with independent-interval central-limit averaging `~ 1/sqrt(m)`) or **higher** variability (`rho > 0`, consistent with accumulating tempo drift or broader rhythmic modulation in longer codas) across all three oceans?

## Datasets & SHA-256 locks

1. `S02` (`pacific_coda_data.csv`): `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`
2. `S782M` (`med.csv`, `clean` rows): `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`
3. `S01` (`DominicaCodas.csv`, `utf-8-sig`): `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`
4. `S19A` (`S19A.csv`, `Focal in {"1","1.0"}`, modal date via `S01`, cross-tag duplicates within `(date, m)` at `<= 0.002 s` excluded on both copies): `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`

## Primary estimand (`P1`)

- Keep codas with `m = nClicks - 1 >= 2` finite positive ICIs and `Duration = sum(ICI_1..ICI_m) > 0`.
- Group into `(date, group, coda_type, m)` cells with `n >= 15` codas; compute cell-level relative duration dispersion `s = SD(ln(Duration))` (`ddof = 1`).
- Within each recording day (`date`) having `>= 3` qualifying cells and at least `2` distinct values of `m` (and non-constant `s`), compute Spearman rank correlation `rho(m, s)` across cells on that day.
- Average `rho` equally across qualifying recording days (`mean_stat`), with two-sided day-level sign-flip permutation test (`2^n` exact when `n <= 16`, else `10,000` draws, seed `20261226`) and 95% day-level bootstrap CI (`5,000` draws, seed `20261226`).

## Pre-registered guards

- `G1`: Robust dispersion `IQR(ln(Duration))` (type-7 linear quantiles `Q3 - Q1`) instead of `SD`.
- `G2`: Echo/multipath guard excluding codas with `min(ICI) <= 0.050 s` before cell filtering.
- `G3`: Restrict to `even` cells (`max(mean_ICI) / min(mean_ICI) <= 1.5`).
- `G4`: Within-day OLS slope `SD(ln(Duration)) ~ 1 + ln(m)` instead of Spearman `rho`.

## Pre-registered decision rule

- **`SUPPORTED`** only if all three independent oceans (`S02`, `S782M` `clean`, `S01`) share the same sign of `mean_stat` under `P1`, each with two-sided `p_day < 0.01`, AND both `G1` and `G2` preserve that sign in all three oceans.
- **`NOT_SUPPORTED`** otherwise.
