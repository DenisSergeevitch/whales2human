# Plan · Inter-coda gap vs. tempo change in chronological single-wearer `S19A` sequences

- **Stage:** Stage 2 (individual vocal repertoire timing dynamics; zero listener claim; reused recordings).
- **Closest prior results & shared recordings:** Direct time-resolved follow-up to `T-2984` (lag-1 coda duration autocorrelation on `S02`/`S01`/`S19A`, where `S01` order is catalogue-neighbour order per `T-1459` rather than guaranteed chronological order). Reuses single-wearer focal tag sequences in `S19A` (`S19A.csv`, with recording dates resolved via `S01` `DominicaCodas.csv` opened with `encoding="utf-8-sig"`, credit: Sharma et al. / Dominica Sperm Whale Project). Distinguishing observation: using chronological tag timestamps `TsTo`, does the absolute tempo jump `|ln(Dur_{t+1}) - ln(Dur_t)|` between consecutive same-type codas grow with elapsed time `ln(dt)` (`beta > 0`, diffusive tempo memory decay), or is tempo variation independent of elapsed gap (`beta <= 0`)?

## Datasets & SHA-256 locks

1. `S19A.csv`: `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
2. `DominicaCodas.csv` (`utf-8-sig`, for `codaNUM2018 -> Date` resolution only): `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`

## Primary estimand (`P1`)

- Keep `S19A` rows with `Focal in {"1", "1.0"}`, valid `Tag`, `guy_coda_type`, `m = nClicks - 1 >= 2` finite positive ICIs, and finite `TsTo`.
- Resolve recording `date` via `DominicaCodas.csv` `codaNUM2018` lookup (asserting non-empty lookup), falling back to modal date per `Tag`.
- Exclude BOTH copies of cross-tag duplicates within `(date, m)` whose ICIs all agree within `<= 0.002 s`.
- Define `Duration = sum(ICI_1..ICI_m)`.
- Group by `(date, Tag, guy_coda_type, m)` and sort chronologically by `TsTo`.
- For each consecutive pair `(t, t+1)` with `0.5 <= dt <= 600.0 s` (`dt = TsTo_{t+1} - TsTo_t`), record `(ln(dt), |ln(Dur_{t+1}) - ln(Dur_t)|)`.
- Pool qualifying pairs within each `(date, Tag)` deployment (`>= 10` pairs and `var(ln(dt)) > 1e-12`), fit simple OLS `|d_lnDur| ~ 1 + ln(dt)`, and extract slope `beta`.
- Average `beta` equally across tags within each recording day (`date`), then equally across recording days (`mean_beta`).
- Inference: two-sided exact sign-flip test over recording days (`2^n` when `n <= 16`, else `10,000` draws) and 95% day-level bootstrap CI (`5,000` draws, seed `20261226`).

## Pre-registered guards

- `G1`: Short within-exchange gaps only (`0.5 <= dt <= 30.0 s`).
- `G2`: Within-tag Spearman rank correlation `rho(ln(dt), |d_lnDur|)` (outlier-resistant).
- `G3`: Echo/multipath guard (`min(ICI) > 0.050 s` on both codas in the pair).
- `G4` (repertoire subset): Restrict to `even` coda sequences (`max(mean_ICI) / min(mean_ICI) <= 1.5`).

## Pre-registered decision rule

- **`SUPPORTED`** only if `P1` has `p_day < 0.01`, AND `G1`, `G2`, and `G3` all preserve the same sign with `p_day < 0.01`. (`G4` is reported as a pre-registered repertoire-subset guard.)
- **`NOT_SUPPORTED`** otherwise.
