# Plan · Click inter-pulse interval (`IPI`) vs. coda duration within single-wearer `S19A` cells

- **Stage:** Stage 2 (individual vocal acoustics and anatomical invariance; zero listener claim; reused recordings).
- **Closest prior results & shared recordings:** Complements `T-2641` (`ipi-mirror.md`, which uses IPI as an individual-whale/acoustic marker) and `T-3531` (chronological single-wearer tempo change in `S19A`). Reuses single-wearer focal codas in `S19A` (`S19A.csv`, with recording dates resolved via `S01` `DominicaCodas.csv` opened with `encoding="utf-8-sig"`, credit: Sharma et al. / Dominica Sperm Whale Project). Distinguishing observation: within the same single-wearer `(date, Tag, guy_coda_type, m)` cell, does coda-mean `IPI` shift systematically with coda duration (`Spearman rho(ln(Duration), mean_IPI) != 0`, indicating acoustic/nasal-sac coupling or measurement bias with tempo) or remain tempo-invariant (`~ 0`, validating `IPI` as a tempo-independent anatomical marker)?

## Datasets & SHA-256 locks

1. `S19A.csv`: `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
2. `DominicaCodas.csv` (`utf-8-sig`, for `codaNUM2018 -> Date` resolution only): `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`

## Primary estimand (`P1`)

- Keep `S19A` rows with `Focal in {"1", "1.0"}`, valid `Tag`, `guy_coda_type`, `m = nClicks - 1 >= 2` finite positive ICIs (`Duration = sum(ICI_1..ICI_m) > 0`), and at least 1 finite positive `IPI_k` (`1 <= k <= nClicks`, `IPI_k > 0.0`, excluding `0.0` padding). Define `mean_IPI` as the mean of positive `IPI_k` values in that coda.
- Resolve recording `date` via `DominicaCodas.csv` `codaNUM2018` lookup (asserting non-empty lookup), falling back to modal date per `Tag`.
- Exclude BOTH copies of cross-tag duplicates within `(date, m)` whose ICIs all agree within `<= 0.002 s`.
- Group into `(date, Tag, guy_coda_type, m)` cells with `n >= 10` qualifying codas and compute within-cell Spearman rank correlation `rho(ln(Duration), mean_IPI)`.
- Average equally across cells within each `(date, Tag)`, equally across tags within each recording day (`date`), and equally across recording days (`mean_stat`).
- Inference: two-sided exact sign-flip test over recording days (`2^n` when `n <= 16`, else `10,000` draws) and 95% day-level bootstrap CI (`5,000` draws, seed `20261226`).

## Pre-registered guards

- `G1` (subset check): Restrict to `even` coda cells (`max(mean_ICI) / min(mean_ICI) <= 1.5`).
- `G2`: Echo/multipath guard excluding codas with `min(ICI) <= 0.050 s` before cell filtering.
- `G3`: First-click `IPI1` only (`IPI1 > 0.0`) instead of coda-mean `IPI`.
- `G4`: Within-cell OLS slope `mean_IPI ~ 1 + ln(Duration)` (ms per log-unit duration).

## Pre-registered decision rule

- **`SUPPORTED`** (tempo-coupled IPI) only if `P1` has exact `p_day < 0.01`, AND `G2`, `G3`, and `G4` all preserve the same sign with exact `p_day < 0.01`. (`G1` is reported as a pre-registered `even`-coda subset check.)
- **`NOT_SUPPORTED`** (no tempo–IPI coupling shown) otherwise.
