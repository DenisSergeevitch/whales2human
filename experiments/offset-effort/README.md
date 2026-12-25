# T-50 | Recording effort

[Result](../../theories/current/offset-effort.md) · [Before replay](plan.md) ·
[Bounded model](addendum.md) · [Small effect extension](small-plan.md)

Run in a checkout of DenisSergeevitch/whales2human at
9fd51e07215717dc339d3bd649c5a0ab28373ac2 with the changes from [#905](https://github.com/DenisSergeevitch/whales2human/pull/905) applied.
Tested with Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0. No hand labels.
The original [offset.py](../offset.py) has Git blob
0426d136b787d2fbdc357eeeedbb66bbe706f85e.
Use an empty external working directory. The output path must be new.

```sh
W=$(mktemp -d)
D="$W/inputs"
OUT="$W/results"
mkdir -p "$D/S01" "$D/S19A"
f=sperm-whale-dialogues.csv
g=dswp-2014-2016-retagged-maor-2025.csv
curl -fLsS "https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/$f" -o "$D/S01/$f"
curl -fLsS "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$g" -o "$D/S19A/$g"
python3 -m venv "$W/venv"
. "$W/venv/bin/activate"
python3 -m pip install numpy==2.3.5 scipy==1.17.0
sh experiments/offset-effort/run.sh "$D" "$OUT"
```

[S01](../../SOURCES.md#s01-dominica-dialogues) by Sharma et al. (2024),
Project CETI and DSWP, supplies dates, roles and timings. SHA-256
`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
[S19A](../../SOURCES.md#s19a-retagged-deployment) by Assayag et al. (2026),
DSWP, only links tag, focal status, Unit and IDN. SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Both hashes checked. Dataset terms separate from paper or code are
unclear. Download from the authors. No source data are distributed.

## Quick check without the simulations

Only the S01 CSV is required to check the two key results separately.
Use the same environment. The first command also prints the by-date
separations, whose four largest values give the fixed four-date bound.
The second prints the maxima from all qualifying refits.

```sh
p=experiments/offset-effort
python3 -IB "$p/validate.py" "$D/S01/$f" "$W/check-pairs.csv"
python3 -IB "$p/validate_subsets.py" "$D/S01/$f" "$W/check-refits.csv"
```

## Audit trail

1. `replay.py` calls the parent selector and predictors, bypassing only
   pressure loading with an empty vector. No sensor result is computed.
   `paired.csv` contains row locators (header 1), predictions, D and bound.
   `replay.txt` contains exclusions, 112/179 wins, swaps and B-only lookup.
   `dates.csv`, `omissions.csv` and `calibration.json` show by-date moments,
   delete-one components and a descriptive REC grouping. The date table
   also gives gains after deleting the day from fitting and evaluation.
2. `validate.py` reads the original S01 separately using Decimal and an
   augmented least squares solution. Compare `independent.csv` to all
   179 primary rows. Expect 50.75089 vs 49.59160, bound 3.55486 ms.
   `geometry.py` applies both all-training fits to old inputs with all
   training donors at application. See `geometry.csv` and `geometry.txt`.
3. The [post hoc date challenge](subsets-plan.md) uses `subsets.py`
   and `validate_subsets.py`. The full run writes `subsets.csv` for all
   64 combinations, with three empty refit rows below 40 pairs. It checks
   fixed bounds by sorting, full and delete-one results against replay,
   and all 61 refitted gains and bounds against `independent-subsets.csv`.
   Expect maxima 4.95494 ms fixed bound, 9.79965 ms refitted bound and
   4.26716 ms observed refitted gain, each on a different subset.
4. `design.py` writes `scenarios.csv` (all effect sizes and Wilson bounds),
   `grid.csv` (screen), `thresholds.csv` (fresh draws) and `sensitivity.csv`.
   `check.py` independently sums probabilities for 30 cells in `analytic.csv`.
   `small.py` repeats the one-hour comparison for a 1 ms change in `small.csv`.
   Expect 12 verified cells, 24/48/72 and 48/72/120 recorded hours on the
   respective grids, and the four one-hour small-effect checks at 288, 768,
   192 and 384 h. The 96 h runs in small.csv reuse the original draws.

## What the simulator assumes

Use the paired contrast in ms. Pool residual sums of squares within
seven dates, divide by 172. For between-date variance use
(MS_between − MS_within)/[(N − sum(n_i²)/N)/(k−1)], truncated at zero.
For a high planning scale solve the Q equation in the plan. This is a
sensitivity value under a working independent, homoscedastic model.
Weights in this diagnostic differ from equal-group weights for estimation.
The seven counts imply CV=sqrt((sample variance−mean)/mean²)=1.288.
The variation may reflect different recording lengths. The archive does
not identify encounters per hour, lost visits or that CV for a fixed hour.

Each visit independently draws R ~ Gamma(shape=1/CV², scale=CV²). Given
successful coverage, retained counts follow Poisson(R × 4 × (h−0.25)
× retention). Whole loss zeroes counts. The effort includes warm-up but
excludes travel, search and access. Overlapping tag views never add hours.
Repeated groups share effects. Yields vary independently. Long visits assume linear yield
after warm-up. Informative length, saturation or difficult access could
change the answer. Use each empty visit in the attrition denominator.
The target is an equal-group mean among scorable visits assuming
noninformative retention.

Gaussian scores have a group intercept plus an encounter increment and
mean residual from n episodes. In conservative runs, each intercept
component has variance tau²/2. For blocks of four with correlation .20
the variance of that residual mean is s²[n+.20(12 floor(n/4)+r(r−1))]/n²
where r=n modulo 4. At zero between SD and independent episodes it is
s²/n. This mean model ignores pointwise prediction bounds. A 5 or 7.5 ms
shift would require larger forecast separations. In the bounded alternative
see [addendum](addendum.md), the magnitude distribution has mean 3.467 ms
and second moment 24.458 ms². At zero the conservative latent encounter SD
is 0.70 × 3.467 = 2.427 ms. The signs are synthetic, and episode spacings
are drawn independently of yield. This does not preserve time order or
the relation of duration to local context. It checks a feasible score range,
without predicting an actual biological effect.

The independent check integrates the corresponding negative binomial
count distribution. For K nonempty visits per unit and G nonempty units,
Var(mean | G≥10) equals the group variance times E[1/G | G≥10].
The group variance is the across-visit covariance plus the remaining
visit variance times E[1/K | K>0]. In the bounded model the same-visit
covariance is 0.49 × (mean magnitude² − delta²) in conservative mode
and the cross-visit covariance is half that. Optimistic covariances vanish.

## Reading the tables

Counts ending 10/50/90 are marginal percentiles. Group intervals use
Student t with G−1 degrees of freedom. Rows include all trials even if
G<10, in which case every decision is false. `positive` and `negative`
mean lower>0 and upper<0. `exclude5` means upper<5, `confirm5` lower>5.
Positive and excluding 5 can coexist. `outside_truth` is two-sided
noncoverage, a false alarm at zero. `conditional_error` excludes refusals.
`naive_null` is the invalid independent-episode z comparison at zero,
with the same abstention rule and known marginal variance. Suffixes
`_lo` and `_hi` give 95% Wilson limits on simulation frequencies only.
The .06 upper gate tolerates one percentage point around a nominal .05.
It cannot prove error control under unmodeled missingness. The seed column
encodes the NumPy SeedSequence integers separated by dots. No adaptive
retesting of empirical recordings occurs.

`tau_cross` switches only between SD, `moment` uses 0.832 ms,
`flat_rate` removes gamma mixing, `no_settle` removes the initial loss,
`slow` halves intensity and `t5` replaces the standardized mean residual
with a scaled t(5). `select` retains 80% of nonnegative latent deviations
and 20% of negative deviations instead of the original whole-visit
survival. At tau=0 all deviations are zero. Under selection, error refers
to the pre-selection population. These are challenges to assumptions.
