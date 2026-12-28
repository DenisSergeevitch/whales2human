# T-3379 · Smooth motion, one stationary source

[Question and limits](../../theories/current/smooth-source.md) · [Plan](plan.md)
· [Original plan revision](https://github.com/weals-theater/whales2human/blob/d42dc2e5a395ddc19c77fd975cdbbefe52a7d647/experiments/smooth-source/plan.md)
· [Earlier construction](https://github.com/DenisSergeevitch/whales2human/pull/3371)

## Inputs

Place these four unchanged files together in an external directory D.
Use the hash checks in [sample.py](sample.py). No data download or
notebook execution occurs in the programs.

* **s19a.csv** — Dominica Sperm Whale Project field recordings,
  Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026),
  [S19A](../../SOURCES.md#s19a-retagged-deployment).
  Save the [retagged CSV at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  under this shorter name. Separate data terms unclear. Link only.
* **pairs.csv** — @lemonleks' [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
  [pair catalogue at 986269c](https://github.com/lemonleks/whales2human/blob/986269cf39559b823b2d07670f07982158bcd7b7/tools/coda-pairs.csv)
  derived from the same observations. Use the full LF file. Link only.
* **sw15_090aprh10.mat**, **sw15_090bprh10.mat** — Ellen Jacobs,
  Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm,
  Stacy DeRuiter and Peter Teglberg Madsen (2024),
  [S06](../../SOURCES.md#s06-depth-and-posture),
  [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Only 10 Hz sampling and pressure depths enter the fit. The JSON files
  contain constructed spline coefficients and selected paths, without
  raw readings. No posture or wearer assignment is used.

## Replay

From the repository root, set D to the absolute input directory.
The reference run used Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0.
Run with assertions enabled. No optimization is required.

```bash
set -eo pipefail
cd experiments/smooth-source
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c witnesses.sha256
python3 -B verify.py "$D" | diff -u results.txt -
python3 -B audit.py "$D" | diff -u audit.txt -
python3 -B test_smooth.py -v
```

Expect three witness checksums, zero diff in both replays and five
passing tests. See [full bounds](results.txt) and the [integer check](audit.txt).
The [synthetic checks](test_smooth.py) cover exact boundary ties,
adjacent pieces through the second derivative, a known emission and
deliberately broken controls, pressures, timings and path labels.

## How to inspect a witness

A mark index is zero-based after the frozen selection, in order of
increasing A file line then original click position. Orders of
emission, reception and file rows can differ. The first pressure
sample is index zero in the source array. Each tag keeps its local
clock for evaluating its trajectory. The B offset in the report
is subtracted for the emission clock only.

Each JSON file gives the reference A line, step in ms, source depth
in mm, indices of reflected arrivals on A then B (the others are
direct), and two lists of control pairs in tenths of a mm, ordered as
in the [plan](plan.md). Use horizontal positions (+radius, 0) and
(−radius, 0) with source (0, 0) in plan view. Any two distinct fixed
bearings give the same distances to that source. A real inter-tag
separation would be an additional constraint.

[verify.py](verify.py) checks the first and second differences of
rational control points, every depth sample and both arrival brackets.
For either choice of ray the range changes by at most the distance a
tag travels. Thus F(t) in the plan increases at least as fast as
C−V. Bound the square root between successive integer nanometres
by integer square root. Take the inward endpoint on each side,
intersect the A and B intervals and round the midpoint to the nearest
nanometre, ties to even. Reject an endpoint or a repeated value.
Check signs before squaring, then bisect each true reception to a
bracket narrower than 0.000001 ms. Range follows directly from its
two time bounds and the rational emission. Report outward limits
for speed, acceleration, pressure, distance and timing. Gaps and
conflict excesses are rounded to the nearest displayed digit.

[audit.py](audit.py) uses only the file pins from the first reader.
It rebuilds elapsed matches and exclusions in integer ticks, uses
de Boor recursion instead of the basis polynomial, and checks the
primary derivative budgets and every pressure sample separately.
It recomputes the emission intersections, distinctness, shortest
gaps and constant-ray contradictions. All control radii also exceed
500 m, an extra diagnostic relevant to [#3389](https://github.com/DenisSergeevitch/whales2human/pull/3389).
Both direct and image ranges therefore exceed 500 m throughout
these examples. The upper bound of 2 km holds on every control for
both rays, hence also on their convex combinations.

## How we found examples

Optional, from the same directory, set OUT to a new external path.

```bash
python3 -B search.py "$D" "$OUT"
for f in *.json; do cmp "$f" "$OUT/$f"; done
```

[search.py](search.py) linearizes each slant distance near a common
horizontal radius and the locally interpolated pressure depth.
It uses an inscribed octagon for each movement limit. The objective
adds the maximum absolute lag residual in metres, maximum pressure
error in metres and the indicated penalty times the sum of the speed
and acceleration bounds in SI units. The fitted controls are rounded
to 0.1 mm. Other solver builds can give different proposals. Always
run the exact checks on a proposal before treating it as evidence.

All choices of ray subsets and search parameters were exploratory.
The timing and pressure acceptance limits in the plan remained
unchanged. A broad trial used 37 returns in the second exchange,
including 15 double reflections. We also tried a 15-return pattern
at several source-depth ratios. At 0.75 on a 1,000 m reference the
nominal lag residual reached 1.524 m after linearization, so we kept
no certificate from that trial. We used 0.70 on 1,200 m instead.
The final [15-return example](2173-15.json) and
[14-return variant](2173-14.json) differ in the assignment at index 41
and the fitted motion. The latter is a post hoc search for a sparser
example. Trials with 12 or 13 returns failed to find solutions for
the tested labels and numerical settings. None of these failures is
an exclusion bound. The [first exchange](2092-3.json) uses three
returns. All three accepted examples use the first grid, 500 ms.
