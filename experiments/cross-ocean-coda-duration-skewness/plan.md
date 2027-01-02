# Plan · Cross-ocean coda duration skewness (`S02`, `S782M`, `S01`, overlapping `S19A`)

- **Stage:** Stage 2 (descriptive acoustic structure of vocal repertoire; zero listener claim; reused recordings).
- **Closest prior results & shared recordings:** Follows `T-2931` (cross-ocean coda duration CV on `S02`/`S01`) and `T-2974` (log-ICI skewness of deep foraging clicks on `S429C`). Reuses the same three independent ocean coda catalogues (`S02` Pacific `pacific_coda_data.csv`, `S782M` Mediterranean `med.csv` `clean` rows, `S01` Dominica `DominicaCodas.csv` opened with `encoding="utf-8-sig"`) plus overlapping single-wearer `S19A` (`S19A.csv`, never double-counted with `S01`). Distinguishing observation: whether within-type log coda duration (`ln(Duration)`) is systematically right-skewed (heavy slow tail, `S_Q > 0`) or left-skewed (`S_Q < 0`) across all three oceans once coda type, click count, group, and recording day are held constant, or whether skewness is ocean-specific or zero.

## Datasets & SHA-256 locks

1. `S02` (`pacific_coda_data.csv`): `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`
2. `S782M` (`med.csv`, `clean` rows): `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`
3. `S01` (`DominicaCodas.csv`, `utf-8-sig`): `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`
4. `S19A` (`S19A.csv`, `Focal in {'1','1.0'}`, modal date via `S01`, cross-tag duplicates within `(date, m)` at `<= 0.002 s` excluded on both copies): `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`

## Primary estimand (`P1`)

- Keep codas with `m >= 2` positive ICIs (`>= 3` clicks) and finite positive `Duration = sum(ICI_1..ICI_m)`.
- Group into `(date, group, coda_type, m)` cells:
  - `S02`: `(Date, Group, CodaType, m)`
  - `S782M`: `(Date, Unit, CodaType, m)` on `clean` rows
  - `S01`: `(Date, Unit, CodaType, m)`
  - `S19A`: `(date, Tag, guy_coda_type, m)`
- Keep cells with `n >= 15` codas and interquartile range `IQR = Q3 - Q1 > 1e-12` of `y = ln(Duration)` (linear interpolation quantiles, type-7 / `np.percentile([25, 50, 75])`).
- Within each cell, compute Bowley quartile skewness:
  `S_Q = (Q3 + Q1 - 2 * Q2) / (Q3 - Q1)`.
- Aggregate equally across cells within each recording day, then equally across recording days (`d_mean`).
- Inference: two-sided day-level sign-flip permutation test (`10,000` draws, seed `20261226`) and 95% day-level bootstrap CI (`5,000` draws, seed `20261226`).

## Pre-registered guards

- `G1`: Classical sample moment skewness `g1 = mean(((y - mean(y)) / sd_pop(y))^3)` (`sd_pop > 1e-12`) on the exact same qualifying cells.
- `G2`: Echo/multipath guard excluding codas with `min(ICI) <= 0.050 s` before cell filtering.
- `G3`: Restrict to `even` cells (`max(mean_ICI) / min(mean_ICI) <= 1.5`).
- `G4`: Restrict to `uneven` cells (`max(mean_ICI) / min(mean_ICI) > 1.5`).

## Pre-registered decision rule

- **`SUPPORTED`** only if all three independent oceans (`S02`, `S782M` `clean`, `S01`) have the same sign of `d_mean` under `P1`, each with two-sided `p_day < 0.01`, and both `G1` and `G2` preserve that sign in all three oceans.
- **`NOT_SUPPORTED`** otherwise.
