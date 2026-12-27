# Replay T-3439

[Result](../../theories/current/three-endings.md) · [Plan before scoring](https://github.com/weals-theater/whales2human/blob/b95a5485a5cdb5f54633ddd5759df5718ef8b496/experiments/three-endings/plan.md)
· [Integer proof and limits](proof.md) · [Expected output](results.txt)
· [Later plan](https://github.com/weals-theater/whales2human/blob/1dcb15514886b49fd129b6eb9feae039aec6d1c4/experiments/three-endings/extension.md)
· [Supplemental output](supplement.txt)

## Quick check without data

Run `python3 -IB experiments/three-endings/small.py` from repository
root. The three lower bounds should be 1/3550, 3/7100 and 3/7100.
This separate check uses only the standard library.

With just the S19A table placed as below, run
`python3 -IB experiments/three-endings/half.py "$D"` for the
supplemental counterexample. This also needs only Python. The
three lower bounds after partial loss round to .002728, .002882
and .002221. This second construction checks exact pace cancellation
and whole duration ranges separately from the optimized filters.

## Original records and code

Set `D` to a directory **outside the repository** containing the 23
files in the [T-429 manifest](../heard-call.sha256). Keep them there.

* `S19A/retag.csv` from [S19A](../../SOURCES.md#s19a-retagged-deployment).
  Dominica Sperm Whale Project recordings. Maor Assayag, Shane Gero,
  Orr Paradise and Roee Diamant (2026), [Exploring statistical relations
  between coda sequences of Dominica sperm whale pairs](https://doi.org/10.1080/09524622.2026.2684665).
  [Retagged table at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  Separate data terms unclear. Link only.
* `S06/*.mat` from [S06](../../SOURCES.md#s06-depth-and-posture).
  Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian
  Beedholm, Stacy DeRuiter and Peter Teglberg Madsen (2024), [The
  active space of sperm whale codas](https://doi.org/10.1242/jeb.246442).
  [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Use the 22 original sensor files for selection and raw vectors.

Use separate checkouts if needed. Point `P` to [experiments/width-guard
at 3cb6ca13](https://github.com/weals-theater/whales2human/tree/3cb6ca137854eaa44dd294e0bfc4db685280eea9/experiments/width-guard)
from #3381. Point `T` to the experiments directory in [b3bc4525](https://github.com/DenisSergeevitch/whales2human/tree/b3bc4525b80f8edf86041a67d0f390ee607d981e).
Keep its sibling tools directory. The replay checks code and data
hashes. The [pair reader](https://github.com/weals-theater/whales2human/blob/3cb6ca137854eaa44dd294e0bfc4db685280eea9/experiments/width-guard/cohort.py)
requires agreement of both T-429 selections and all comparison times.
This includes the original orientations, with [known selection
limitations](../../discoveries/compass-repair.md). The 14 date codes
in the output are year and day of year. All are reused, including
same-date S01 annotations. No held-out events.

## Replay the original and the supplement separately

Linux x86-64, CPython 3.12.16, NumPy 2.3.5, SciPy 1.17.0. Review code
before running. Use Bash from the root with assertions enabled.
The original command stands alone. The longer second command covers
the supplemental count and skips movement scoring. It rechecks the
entire candidate list, including the original 2,048. There is no
manual scoring or saved model.

```bash
set -eo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
N=experiments/three-endings
python3 -IB "$N/replay.py" "$D" "$P" --ref "$T" | diff -u "$N/results.txt" -
python3 -IB "$N/replay.py" "$D" "$P" --ref "$T" --extension | diff -u "$N/supplement.txt" -
```

A separate post hoc check of the one pass under the stronger pace
controls needs only S19A, the pinned code at `P`, NumPy and SciPy.
Run `python3 -IB "$N/all_paces.py" "$D" "$P"`. The numerical margin
after deduction is .0003049930533. For each arm the exact minimum
before deduction exceeds .000305. The script appends the other two
pace equations before reconstructing rational weights at 12 digits.
These diagnostic filters are separate from those used for movement.

## Reading the checks

* [triples.py](triples.py) checks pair obstructions again using
  integer endpoint jumps or direct intervals. It constructs triples,
  checks the three exact exclusions in order and chooses the planned
  sample. Dates absent from a solver block have zero programs there.
  The SHA-256 digest covers one comma-separated line-number
  triple per line in solved order, with LF after each. A separate
  scalar enumeration with decimal seconds reproduced the digest.
  The whole-class bound in [proof.md](proof.md) is a later check.
* [filters.py](filters.py) originally solved 2,048 primary programs
  and 435 for each diagnostic. It recomputes signed gains and
  forms the planned numerical upper bounds. The largest discarded
  primary bound is .000077761. A value below the practical floor
  of .0001 need not be exactly zero. Solver ties can depend on the
  build. Start by comparing counts and margins.
* [certify.py](certify.py) tests both abstract examples. It uses
  #3381's separate determinant enumeration and distance formula for
  all retained shapes. All 130,500 random interior checks pass.
  On the highest margin it reconstructs rational weights with exact
  equality and budget constraints. The first positive witness digest
  uses ASCII, denominator first, then three rows of 61 space-separated
  integer numerators, LF after each line. [small.py](small.py) provides
  a different explicit solution. Neither changes the fitted weights.
* [motion.py](motion.py) keeps disjoint records and checks paired
  cyclic assignments within each linked group. A second calculation
  uses angles between normalized vectors from the 10 Hz file at all
  21 shifts. The magnetic post, pre and difference coefficients are
  −8.66, +6.73 and −15.39. The acceleration difference is −15.74.
  These coefficients divide by a small guaranteed gain.
* [power.py](power.py) reuses the same three possible assignments
  for 1,024 random draws per condition. Positive difference, positive
  post alone and full passes are separate columns. Intervals are
  95% Wilson bounds for simulation counts only. Full passes are
  structurally impossible. Dropping the largest date leaves no data.
  The first block of the output reproduces the [pair clipping
  example](https://github.com/weals-theater/whales2human/blob/3cb6ca137854eaa44dd294e0bfc4db685280eea9/experiments/width-guard/clipping.py)
  on the same source rows, including +.837 to −.415.
* [extension.py](extension.py) repeats primary decisions on the
  original sample and completes the remaining 3,011. Each part's
  digest covers checked decisions in order. For each write its
  comma-separated line numbers, a space, the exact lower or upper
  bound in Python Fraction format and LF, all ASCII. See [the
  proof](proof.md#certifying-a-whole-count-at-the-practical-floor)
  for how the rational bounds establish the count.
