# Reproduce T-3498

[Question and result](../../theories/current/isolated-dip.md) ·
[Original plan](https://github.com/weals-theater/whales2human/blob/72ba650abc5e415bd4daa22c2a2e11b16fcd7f5f/experiments/isolated-dip/plan.md) ·
[Later sensitivity plan](https://github.com/weals-theater/whales2human/blob/33fc423ef3509a63cff34465bef3f5d9633fb18e/experiments/isolated-dip/weaker.md) ·
[Proof](proof.md) · [Expected output](results.txt)

The replay verifies the roster, all bounds and both predictions.
It needs the original input files and pinned selection readers.
No optimizer or manual decisions are necessary for verification.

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
  Use the 22 original sensor files for selection only.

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

## Run

Use Linux x86-64 with CPython 3.12, NumPy 2.3.5, SciPy 1.17.0 and
assertions on. Review code before running. Use Bash in the root.
No movement contrast is computed here.

```bash
set -eo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
N=experiments/isolated-dip
python3 -IB "$N/replay.py" "$D" "$P" --ref "$T" | diff -u "$N/results.txt" -
```

Expect no differences. The first two output lines use the old
T-429 labels "fresh" and "rest" for the two parts of that roster.
Both have already been studied. In the earlier binary comparison
"unresolved" is the single edge remaining after exact exclusions.
The next two integer checks prove the required gains on that edge.
The replay supplies no movement score or new biological observation.

## Reading the certificates

The header in the S19A table counts as line one. No enumeration
over the combinatorial space of all packings is needed.

* [replay.py](replay.py) loads the records and rechecks #3381.
  [verify.py](verify.py) constructs the candidate pairs and checks
  every positive example. [model.py](model.py) computes the exact
  timing vectors. Profiles use 10⁻¹⁶ s ticks. Floating point in the
  new verification is only for printing gains and ratios.
* In [certificates.json](certificates.json), each member of
  `rows` gives two S19A lines and a list of zero-based index,
  signed integer weight pairs. Unlisted weights are zero. Divide
  by the absolute sum. Index 0 means 1.5 s, index 60 means 7.5 s.
  The list `single` selects 67 rows. For the unrestricted example
  take the 65 pairs in `complete` and the four in `double`. The
  latter give two rows each, in order of increasing first-arm width.
  Some single-row examples serve both packings.
* The `single_windows` and `complete_windows` lists give credits by
  S19A line on the closed interval from that call's start through
  18 seconds later. [packing.py](packing.py) checks coverage and selections
  separately on each tag. Running this file alone checks 100
  synthetic graphs with seed 34661 against exhaustive enumeration.
  A star graph shows that some valid bounds can be loose. A pair
  exactly 18 seconds apart fails spacing.
* [weaker.json](weaker.json) lists the one-row packing for the
  10% test, the weights for these pairs and for every surviving
  original pair. For the unrestricted example replace 3038/3048 by
  `double` and `triple`. [stress.py](stress.py) checks the width
  ranges for each row. The three rows combine as described in the
  [proof](proof.md). The stress test inherits the one-row cover
  and supplies a new cover for complete observations.
* In `blocked`, after each pair come nuisance coefficients,
  positive terms for each arm and subtracted terms for each arm.
  Coefficients again use zero-based sparse pairs. The 15 controls
  are constant, time, eleven onset widths in increasing order, then
  the first and second pace profiles. Pulse indices refer to the
  lexicographically sorted list of distinct endpoint pairs.
  These five exclusions affect the original scalar selection.
  The five complete-profile ambiguities on line 1198 follow by
  algebra from the input durations and paces alone.

## How the examples were found

We first discarded edges by identities that apply to every possible
decoder of the specified kind. With a variable for each remaining
edge and a constraint for every closed 18-second interval starting
at a call, we maximized the number of selected edges. We used
SciPy HiGHS linear and integer programming. The linear relaxation
proposed interval multipliers. We scaled them to integer credits,
combined contributions and checked every edge again.

For a proposed pair we used two nonnegative weight parts per time,
a unit absolute budget and a variable for the least gain. We
maximized it over all endpoint vertices with the controls set to
zero. In the supplement we also bounded the opposite arm's maximum
from above by a variable for each arm. Nonnegative dual multipliers
suggested the five obstruction certificates. For a positive row
we solved the homogeneous control system again by rational
elimination, rounded free coordinates, recomputed pivots and
cleared denominators. All acceptance tests use integer inequalities.
A failed fit could lead to trying a different packing. A failure
by itself never lowered an upper bound.

During the isolated search we tried splitting one width range
into two and also splitting both. Two rows sufficed on each of
four pairs. During the supplement that construction did not give
the 68th pair. After trying narrower intervals we kept a third
row and derived an exact ambiguity on line 1198. Both changes
concern the proof for the unrestricted decoder. Neither changes
the planned one-row tests. The bounds between the two tested
amplitude limits follow from the final coefficients.

## Independent calculation

A separate local check read the printed decimals as rational
numbers on all 551 lines. It used the pinned #3381 enumeration
of endpoint vertices with added corners at restricted widths and
computed overlaps as differences of clipped ramps. It agreed on
all 79 original and 76 supplemental rows, the five scalar
obstructions, and the 56 original projections passing without a
refit. A second construction of the candidate graphs and interval
counts reproduced all four maxima. Direct rational interpolation
also recovered the five ambiguities. These checks used the same
records. The files here are sufficient for a separate verification
of every bound without the search or the alternative implementation.
