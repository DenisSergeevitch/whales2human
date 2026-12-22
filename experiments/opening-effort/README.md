# Reproduce the equal-hours comparison

[T-964 report and interpretation](../../theories/current/opening-effort.md)
· [original plan](plan.md) · [checks before simulation](checks.md)
· [calibration after the screen](calibration.md)
· [wider check after another null](robustness.md)

[S01](../../SOURCES.md#s01-dominica-dialogues) is the dialogue table
of Sharma et al. (2024), Project CETI and Dominica Sperm Whale Project.
[S19A](../../SOURCES.md#s19a-retagged-deployment) is the retagging by
Assayag, Gero, Paradise and Diamant (2026) of DSWP recordings, including
overlapping days. Neither table has an identified standalone dataset
license here. Download separately under the linked terms. SHA-256 for S01
`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`,
S19A `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Known stop flags come through W02 [dive.py](../dive.py) from
[Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture) (CC BY 4.0).
They are suspected releases. No raw sensor files used.

## Run from this checkout

Tested with Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, xlrd 2.0.1.
The original [#62 script](../paired_opening.py) imports xlrd even in
dialogue-only mode. Use an environment with these installed. All inputs
are outside the tree. No transfer sheets or audio are needed.

```sh
D=$(mktemp -d)
mkdir -p "$D/S01" "$D/S19A"
f=sperm-whale-dialogues.csv
g=dswp-2014-2016-retagged-maor-2025.csv
curl -fLsS "https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/$f" -o "$D/S01/$f"
curl -fLsS "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$g" -o "$D/S19A/$g"
sh experiments/opening-effort/run.sh "$D" "$D/results" 3
python3 -IB experiments/opening-effort/threshold.py "$D" "$D/results"
python3 -IB experiments/opening-effort/copies.py "$D"
for f in design.csv reference.csv robust-summary.csv threshold.csv coverage.csv
do
    diff -u "experiments/opening-effort/$f" "$D/results/$f"
done
```

Use a new output path on each run. The last argument limits parallel jobs,
default 1. The full run handles large simulated budgets. For just the
empirical checks use a separate directory and run:

```sh
P=experiments/opening-effort
python3 -IB "$P/replay.py" "$D" "$D/replay" --verify
python3 -IB "$P/coverage.py" "$D" "$D/replay/coverage.csv"
```

Expect 174 matching keys, .054722 and .058819 mean date losses and
−.004097 saving. [validate.py](validate.py) independently parses decimal
times, constructs histories and uses a different optimizer. All thresholds,
profiles and the release sensitivity are in code. No manual decisions.
Minor floating differences may occur across numerical libraries.

## What is generated

- [replay.py](replay.py) writes original and stop-screened date, variance
  and feasibility CSVs plus clock occupancy. `original-dates.csv` gives
  held-date scores. The last two columns use the full-development models
  and are design quantities. In the variance tables, with k groups and N
  pairs, divide the within-group sum of squares by N−k. Divide the sum
  of size-weighted squared group mean deviations from the pooled mean by
  k−1. Their difference (between minus within) divided by
  `(N−sum(n_i²)/N)/(k−1)` estimates between-group variance. Keep the
  raw value and truncate only for the SD. The equal-date estimand is
  unchanged by using size weights for this decomposition.
- [simulate.py](simulate.py) uses independent streams of NumPy PCG64
  seeded by 621221 and stage, regime, duration and variant identifiers.
  Budgets in a run are nested prefixes. Screen, verification and later
  checks use fresh streams. These are fixed designs. Never monitor the
  running score to decide when to stop. The original screen uses 12,000
  studies, verification 40,000. Simultaneous simulated laws share
  features and uniforms. Read the [plan](plan.md) for assumptions.
- After whole losses, counts are Poisson with mean rate × usable hours
  × retention × Gamma multiplier, equivalent to independent thinning.
  The multiplier has mean one and CV 1.5113. Profile probabilities
  are independent of counts in the main comparison. An encounter
  draws a date profile then blocks of four adjacent retained feature
  rows circularly within date. No response history is regenerated.
  Each outcome uses a normal score with group and encounter variance
  shares .20 and .20 in the conservative setting and independent
  remainder. These are latent correlations, not Brier correlations.
- [coverage.py](coverage.py) checks support independently of outcomes.
  Gamma mixing gives negative-binomial counts. Conditional on K active
  groups, the count with at least one visit of ten pairs is binomial.
  Subtract each cue deficit by convolving circular block counts within
  visits, then visits within groups. Track 0–9 cues, saturating the
  two other counters at 12 and 5. The deficits are disjoint once there
  are ≥50 pairs. Truncated tail mass is below 4e−11 at 384 h.
  The last three columns in [coverage.csv](coverage.csv) compare modeled
  group probability with the binomial minimum for five qualifying groups
  and solve for the rate needed to pass both count gates 80% of the time.
  This post hoc pilot calculation ignores the cue floor.
- `screen-*`, `verify-*`, `stress-*` CSVs report all laws. At risk
  `mid=(a+b)/2` the mean gain is zero **at every template**. Numeric
  alternatives add t(a−b) to logit(mid), solving for the desired
  expected gain. `mixture` mixes mid and pointwise best answers.
  `same_tilt` holds t fixed after changing template weights.
  `selective` drops half the quick outcomes. The nominal delta there
  is *before* selective loss. Inspect `mean_estimate` for bias.
- [calibrate.py](calibrate.py) estimates the two critical values
  separately and checks them on 50,000 independent simulations.
  [challenge.py](challenge.py) then tests them with a constant-risk null
  and/or template-specific yield (20,000). For a common risk with equal
  average scores use `sum(w·mid·(a−b))/sum(w·(a−b))`. In the attached
  yield model select among all seven dates uniformly and multiply
  expected yield by its pair count divided by the seven-date mean.
  Replace gamma variation, retain Poisson draws and whole losses.
  For the expected contributing mix weight each profile by its
  probability of at least one pair. The two visits are independent
  in their counts and profiles, so this also applies within active groups.
- [robustness.py](robustness.py) uses 40,000 training and 40,000 new
  studies per setting. It **retargets** .005 for each yield model. Use
  the most conservative cutoffs over the laws. A constant risk as high
  as .74 is a stress, not an observed frequency. Conservative four-hour
  visits failed through 576 h. A separate extension tried 672, 768,
  960 and 1,152 h. Preserve both sets of results.
- [weak.py](weak.py) projects hours from the simulated mean standard
  error at H=3,072 h as `H×[(1.960+0.842)SE/delta]²`. This estimates
  80% detection ignoring support and Monte Carlo uncertainty. It checks
  the nearest 24 h and neighboring doubling points with 5,000 fresh
  studies. Two .001 cases failed a Wilson check at their upper point
  (optimistic 1 h and conservative 4 h). An extra doubling uses 12,000.
  A projection itself never counts as a pass.
- [variation.py](variation.py) refits after dropping each scored date
  and social unit. `folds-*` substitutes the parent held-date forecasts
  as templates with 12,000 new studies. This post hoc stress uses a
  different model pair for each profile. On the historical counts at
  midpoint risk, summing `(n_i−1) × mean conditional gain variance` and
  dividing by N−k gives expected within variance for independent labels.
  Its square root is .00952 frozen or .01896 held-date, compared with
  .00848 (training) and .01976 (held-date) observed. This illustrates
  sensitivity to model fitting. Do not transfer these variances to a new
  site without checking.

## Review tables

[tables.py](tables.py) produces the following short summaries. Values
are fractions, labels 0 optimistic and 1 conservative. Each visit can
yield zero pairs. Medians include all studies. Wilson limits measure
simulation error only. An undefined conditional rate is missing.

- [design.csv](design.csv) gives original first verified budget, then
  first passing calibrated budget and its counts. Groups are independent
  units, visits are contributing attempts, mixed groups have both A
  classes. Suffixes 10, 50, 90 indicate percentiles. False positive
  means claiming a positive direction under the null in all studies.
- [reference.csv](reference.csv) gives original Student results at
  192 h. `above_zero` and `below_zero` are directional exclusions.
  `reject_zero` sums both, `conditional` conditions on support.
  `exclude_useful` means upper limit below .005. `exceed_useful` means
  lower limit above .005. `naive` ignores dependence conditional on the
  same eligibility rules, with misses counted as inconclusive.
- [threshold.py](threshold.py) regenerates the verification stream
  and checks that the directional decisions agree. [threshold.csv](threshold.csv)
  separates these from point estimates reaching .005 and lower limits
  exceeding it. [copies.py](copies.py) uses the earlier B classes to
  check an archive-only upper bound. It holds every input class fixed,
  a stronger constraint than preserving a smoothed fraction alone.
- [robust-summary.csv](robust-summary.csv) gives minima of success
  probabilities and maxima of conditional errors across both yield
  models and corresponding laws. Counts in this summary are medians
  **under gamma yields only**. The full files give both models.
