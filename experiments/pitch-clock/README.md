# Replaying T-3797 · Signed pitch at the third click

Performed by: @weals-theater with OpenAI Codex

[Finding](../../theories/failed/pitch-clock.md) · [First plan](plan.md)
· [Post-score selection](selection-plan.md) · [Post-selection timing](shift-plan.md)

## External directory D

Keep the original observations outside the checkout. Only aggregate
scores and a few row numbers for diagnostics are included.

* Save Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant's
  [S19A](../../SOURCES.md#s19a-retagged-deployment) [retagging at
  aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  as `$D/s.csv`. [Paper](https://doi.org/10.1080/09524622.2026.2684665).
  The data terms are unclear. See the first digest and the full list of
  22 tag labels in [heard-call.sha256](../heard-call.sha256).
* Under `$D/S06/` save the fourteen MAT files whose relative paths
  start with S06/ in [inputs.tsv](../coda-in-progress/inputs.tsv).
  Use the supplied URLs, original names and digests. No other entries
  needed. Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen,
  Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen,
  [S06](../../SOURCES.md#s06-depth-and-posture) [Mendeley Data
  v2](https://doi.org/10.17632/msvscjgtfp.2), [paper](https://doi.org/10.1242/jeb.246442),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We repair,
  interpolate and summarize pitch and pressure. 115b excluded because of
  posture. Same Dominica Sperm Whale Project encounters across both inputs.
* Use [s06](../../tools/s06.md) as in [1e6b6164](https://github.com/DenisSergeevitch/whales2human/tree/1e6b61647f3e77662b471d4f9e1e9b0abd005917)
  and [T-1632](../behaviour-labels/README.md) coverage. The main program
  checks its dependencies and raw input digests. Retrospective calibration
  and provisional identities limit all forecasts.

## Commands

From repository root on Linux with Bash, Python 3.12.16, NumPy 2.3.5,
SciPy 1.17.0. Set D to the external directory. No network or writes
by the Python scripts. Keep assertions enabled.

```bash
set -eo pipefail
export OPENBLAS_NUM_THREADS=1
E=experiments/pitch-clock
python3 -IB "$E/score.py" "$D" | diff -u "$E/results.txt" -
python3 -IB "$E/selection.py" "$D" | diff -u "$E/selection.txt" -
python3 -IB "$E/shift.py" "$D" --pilot | diff -u "$E/pilot.txt" -
python3 -IB "$E/shift.py" "$D" | diff -u "$E/shifts.txt" -
python3 -IB "$E/verify.py" "$D" | diff -u "$E/check.txt" -
```

In [score.py](score.py) the matrix pseudoinverse fits a harmonic at each
candidate frequency. For phase components P,Q the columns are a cosine
and sine solution evaluated at both outcome times and differenced. Use
`--support` for filters only. The main mode re-reads the predictors
with all pitch and depth samples at or after onset removed. A read of
any such sample fails. This verifies the forecast features after the
shared calibration, not that the calibration can run online.

[verify.py](verify.py) is a separate agent's calculation of the original
and fixed-frequency fits. It uses decimal times, complex phase changes
and augmented least squares and shares the source data and s06 repairs.
It caught a floating-point boundary in the preliminary coverage pass
([line 1165 note](selection-plan.md)). Compare all five MSEs, held
groups, dates, omitted fits and worst row to [results.txt](results.txt).
Expect small last-digit changes in [check.txt](check.txt) on other BLAS
builds. The primary gains agree to six decimal places.

[selection.py](selection.py) compares filtering before or after fitting
while excluding the full test group. A leverage number is a change in
the weighted F minus H gap under one test deletion with no refit.
[selection.txt](selection.txt) lists the mask transitions for each date.
[shift.py](shift.py) reuses the masks but computes movement features
in batches, fits all four models from the same training moments, then
checks features and scores against the original implementation at 0
and, on the fine grid, ±0.5 seconds. Its draws translate all reads
together within each connected group. The [pilot](pilot.txt) and
[full map summary](shifts.txt) include earlier and later counts.

## Between posture corrections

[Review sensitivity](calibration-plan.md) · [Scorer](calibration.py) · [Full grid](calibration.txt)

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/pitch-clock/calibration.py "$D" | diff -u experiments/pitch-clock/calibration.txt -
```

Original inputs and exclusions. Off-tag samples already removed from
the pitch series are also trimmed from the raw accelerometer before
using the same sample indices. The first local run stopped on this
array-length mismatch, before any gain was computed. Read E/L as
earlier/later for each active interval, in the printed order. The
same choices need not hold across all gaps. All 32 choices are
stress cases, with no estimated probabilities.
