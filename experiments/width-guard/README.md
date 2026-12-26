# Replay T-3381

[Question and results](../../theories/current/width-guard.md) ·
[Plan before analysis](https://github.com/weals-theater/whales2human/blob/6417b4bb19284e1e75c28ebe66f0c05dcabae049/experiments/width-guard/plan.md) ·
[Implementation choices](https://github.com/weals-theater/whales2human/blob/d774c28bcc1ace463bc0a0d488776aedf1877ee5/experiments/width-guard/methods.md)
· [Interval identities](obstruction.md)

## Inputs

Use a directory `D` outside this repository. Every file must match
[the T-429 manifest](../heard-call.sha256). Keep the raw data there.

* `S19A/retag.csv` from [S19A](../../SOURCES.md#s19a-retagged-deployment).
  The Dominica Sperm Whale Project collected the recordings. Maor
  Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026),
  [Exploring statistical relations between coda sequences of Dominica
  sperm whale pairs](https://doi.org/10.1080/09524622.2026.2684665).
  Use their [retagged table at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  Separate terms for the data are unclear. Link only.
* The 22 `S06/*.mat` files from [S06](../../SOURCES.md#s06-depth-and-posture),
  Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian
  Beedholm, Stacy DeRuiter and Peter Teglberg Madsen (2024),
  [The active space of sperm whale codas](https://doi.org/10.1242/jeb.246442).
  [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The T-429 readers [stillness.py](../stillness.py) and
[stillness_check.py](../stillness_check.py) must agree on every
selected row and every comparison tick. Both use the original
orientations for membership only. This deliberately retains selection
on files with [known orientation errors](../../discoveries/compass-repair.md).
The [T-1632 attachment table](../behaviour-labels/deployments.csv)
and [record faults](../../tools/s06.py) supply the extra screens.
The code verifies the reader and table hashes used by
[#3372](https://github.com/DenisSergeevitch/whales2human/pull/3372).
The earlier PR need not be merged or checked out.

## Commands

Use Bash from repository root with the release above and the
environment used here, CPython 3.12.16, NumPy 2.3.5 and SciPy 1.17.0
on Linux x86-64. Leave assertions enabled. Review the code before use.

```bash
set -eo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
E=experiments/width-guard
python3 -IB "$E/check.py"
python3 -IB "$E/clipping.py" "$D" | diff -u "$E/clipping.txt" -
python3 -IB "$E/replay.py" "$D" | diff -u "$E/results.txt" -
```

For a later checkout in which a dependency has changed, pass
`--ref "$OLD/experiments"` to the second command, where `OLD` is
a full checkout of [b3bc4525](https://github.com/DenisSergeevitch/whales2human/tree/b3bc4525b80f8edf86041a67d0f390ee607d981e).
No other manual steps or fitting. The first command is a quick
synthetic test without external inputs. The second needs only the S19A table. The third includes the
synthetic suite and requires the complete archive.
Allow several minutes for the two readers and the linear programs.

## Numerical checks

[The solver](guard.py) enumerates interval vertices in units of
10⁻¹⁶ seconds. The input reader checks every gap sum and pace used
in the optimization can be represented exactly at that resolution.
For each solved pair let F be the matrix of signed pulse rows and X
the nuisance rows. For nonnegative weights z summing to one and any
coefficients u, the largest absolute element of zᵀF + uᵀX bounds
the minimum gain from above. This follows by averaging gains and
using the filter's unit one-norm budget. Normalize the solver's
inequality multipliers and rescale its equality multipliers by the
same total. Check the resulting upper bound against the minimum
gain as well as primal feasibility, even for discarded filters.

The numerical tolerance is 10⁻⁷ and the margin subtracts 10⁻⁸
from the worst recomputed vertex. [The exact check](identity.py)
uses rational arithmetic and interval addition to explain the loss
of pairs independently of the optimizer. It was added after seeing
the duration distribution. It has no vote in the empirical test.
Solver tie choices may vary across builds. Compare the counts and
margins before comparing final printed digits of a noisy score.

Run `python3 -IB "$E/witness.py"` to verify the separate positive
example using just the standard library. The full replay also checks
the two eligible durations and pace values are inside its bounds.
[check.py](check.py) independently intersects every pair of lines
for each retained interval family, uses center distances for overlap,
and recomputes both raw sensor contrasts at all 21 clock shifts
with the angle between normalized vectors via the half-angle formula.
See [results.txt](results.txt) for every exclusion, numerical check,
date, shift and calibration. The rotation columns for positive signs
alone are diagnostics. Only the column requiring all four criteria
counts for the conditional detection fraction.

[clipping.py](clipping.py) is a separate post-score example. It
reconstructs the single filter from the two S19A durations and pace
predictions. Given a constant nonnegative baseline B and a unit pulse
h, clipping the post trace to zero makes the effective dip min(B,h)
at each sample. Shift just one event at a time at the nominal center.
The first row of each case reports the change in the planned coefficient.
The second reports the signed dot product with the separate integer
witness, normalized by its absolute sum. Compare signs within a row.
The recorded grid follows exploratory checks of integer and fractional
widths, small center shifts and constant and varying baselines. It is
a constructive example. No scoring rules changed.
