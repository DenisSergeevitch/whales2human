# T-4006 · Two marks on each of four buoys

27 December 2026 · Performed by: @weals-theater with OpenAI Codex ·
[Result](../../theories/failed/buoy-pairs.md) ·
[Aggregate output](results.txt)

## Replay

Run from the repository root with Python 3.11+. We tested Python
3.12.14. The first three commands use only the standard library and
[existing T-1469 tables](plan.md#selection). For `tracks.py --remote`
install h5py, NumPy and SciPy (tested 3.16, 2.3.5 and 1.16.2). It uses
the [T-1469 reader](../s09_3of4_pace.py) to retrieve navigation with
HTTP range requests. The [local alternative](#source-files) needs
only h5py and NumPy. All other commands below use the standard library.

```sh
python3 -I experiments/buoy-pairs/score.py
python3 -I experiments/buoy-pairs/check.py
python3 -I experiments/buoy-pairs/positions.py
run=$(mktemp -d)
python3 -I experiments/buoy-pairs/tracks.py --remote "$run"
python3 -I experiments/buoy-pairs/clocks.py "$run"
python3 -I experiments/buoy-pairs/witness.py "$run"
python3 -I experiments/buoy-pairs/verify.py "$run"
```

The working directory `"$run"` holds two local files. `tracks.py`
creates `station-mm.tsv` from original navigation. `witness.py`
uses that geometry and the marks to create `proofs.tsv`. The last
step checks all 93 fitted examples without rerunning the searches.
Only aggregate results are included here.

To inspect an example locally, use the first three fields to find
two lines in the ordinary or zero-window click table, header counted
as line one, in reference order. In `proofs.tsv` the `test` field
records `duration` or `geometry` for exclusions and `open` otherwise.
A dash indicates no witness.

* `stationary` gives x y depth (mm), T U (µs from segment start)
  and four two-digit codes in ABCD order. The first digit applies to
  the first line, the second to the second line. Codes 0,1,2,3 mean
  T direct, T reflected, U direct, U reflected.
* `distinct` gives x y depth time twice in the same units, each
  row a direct pulse. Coordinates use positive depth down and the
  horizontal origin of A at the first row. The station coordinates
  use this same origin and row order.

The quick check recomputes predicted times with decimal square roots.
Maximum absolute error was 999.355 µs over 19 stationary fits and
900.719 µs over 74 separate pairs of positions. The 14 overlaps were
11 on 24 December and three on 2 January. The two distinct positions
were 661 to 6,896 m apart in those examples. No claim that all
examples fit one global trajectory.

## Decisions in order

The [first plan](https://github.com/weals-theater/whales2human/blob/2d9d6a3e148833951094c4c67f009f135b2a65fb/experiments/buoy-pairs/plan.md)
uses [T-1469](../../theories/current/s09-3of4-pace.md) mark tables by
@meowfield and the previously inspected
[T-2905](../../theories/current/surface-delay-budget.md) and
[T-3114](../../theories/failed/common-surface-source.md) outcomes.
All dates exploratory, no trained model or new encounters. Each later
plan was committed locally before its calculation. Publishing the
last plan ran alongside implementation and testing.

Of 15,301 rows, 1,786 lacked four complete arrivals. Thirteen otherwise
eligible pairs on 11 December lacked geometry. No covered pair came
from 8 January. Six dates gave 336 pairs, four gave the 108 that met
the original reference limit. They came from 40 segment-specific
unordered track pairs, all different track IDs within a pair. Two
track pairs sharing one ID contributed 50 cases. Omitting whole dates
shows sensitivity to recording reuse. There is no independence-based
confidence interval over clicks.

| UTC date | All pairs | Require ≥3 by local gaps | Reference subset | Require ≥3 by local gaps | Synchronized exclusions in subset | Synchronized exclusions on other dates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 7 Dec 2023 | 5 | 1 | 0 | 0 | 0 | 23/108 |
| 24 Dec 2023 | 158 | 76 | 73 | 11 | 12 | 11/35 |
| 29 Dec 2023 | 56 | 45 | 0 | 0 | 0 | 23/108 |
| 2 Jan 2024 | 98 | 28 | 28 | 6 | 7 | 16/80 |
| 4 Jan 2024 | 14 | 8 | 6 | 2 | 3 | 20/102 |
| 11 Jan 2024 | 5 | 5 | 1 | 1 | 1 | 22/107 |
| Total | 336 | 163 | 108 | 20 | 23 | |

### Local gaps

Each gap that exceeds the single-pulse limit requires a positive
emission spacing in an interval. The same set of emission times must
supply all required spacings. In [bound.py](bound.py) assign each
interval to any two times and test the difference inequalities for a
negative cycle. A pass only constructs a set of times. One time can
supply both paths of a pulse, so intervals containing zero impose no
positive spacing. The [plan](plan.md) gives the separate horizontal
range test that can rule out one pulse in this case.

* In the 108, lower bounds of 2, 3 and 4 occurred 88, 19 and 1 times.
  The predicted strict majority failed overall and omitting each date.
  Keeping disjoint rows gave 20/107 at three or more. Allowing removal
  of any one buoy per example gave 10/108. Each single change to
  ±3 ms, 1 m, 5 m or 20 m/s left 20/108. The joint stress left 19.
* One pair requires **four**. It has three disjoint necessary spacing
  intervals. Three times would make the two shorter spacings sum to
  the longest. Their largest possible sum falls short. Counting just
  distinct spacings misses this contradiction.
* All 336 give 173, 86, 66 and 11 bounds of 2 through 5. Losing a
  buoy leaves 126 requiring ≥3. All eleven bounds of five come from
  29 December. In each, no signed sum of a nonempty subset of
  the four required intervals contains zero. Four edges on four
  times must include a cycle, including a two-edge cycle for
  repeated edges. Summing around it must give zero. Five times
  suffice in this relaxation.

[check.py](check.py) reconstructs the pairs by a separate timestamp
join and uses interval sums, signed cycles and decimal depth arithmetic.
It matched 3,360 bounds. A separate Codex agent working directly
from the plan and TSVs reproduced the 20 and date totals. Among
166 true simulated surface returns above the picker floor none
failed. All 166 splices replacing three gaps with zero also passed.
The test can miss a wrong match. All 166 moving controls allowed two
emissions. Placing the other pulse below the farthest buoy required
at least three from one source in every control.

### Constructive checks under free offsets

The [second plan](https://github.com/weals-theater/whales2human/blob/f8662083426d06f64648b33a0bd45baa99efecd2/experiments/buoy-pairs/positions-plan.md)
added no vetoes from common depth over possible two-pulse spacings.
With arbitrary missed direct arrivals, a stationary source can
realize every set of times found using the direct-only gap intervals.
Give each buoy a clock offset splitting its residual between the two
arrivals. This upper bound meets the lower in 31/336, including all
eleven at five. Separately, allowing reflections gave stationary
two-pulse fits for 82/88 still open in the reference subset. Six
remained unresolved. Each witness used its own clock offsets, with
76–486 ms spread in the first solutions. These are neither minimum
spreads nor a shared calibration. On the original geometry, distinct
direct locations on unchanged clocks fit 264/336 and 73/108, including
51 of the 82. These overlaps use different clock assumptions.
Inverting four direct arrivals requires a nonnegative reference
range. The implementation also skips a root if any other proposed
range is negative. Removing that extra check reproduced 264/336
and all synchronized fits.

### Synchronized clocks and new positions

The [third plan](https://github.com/weals-theater/whales2human/blob/4bb725466912540890c9103fcf76fa27342e6bfb/experiments/buoy-pairs/clocks-plan.md)
replaced free offsets by explicit tolerances. It bounds all eight
distances back to the first source position, allowing motion and
either path for either pulse. For every possible spacing bin and
assignment, differences of squared ranges bound the same affine
function over the four horizontal receiver positions. Its four
values have a known linear dependence. [sync.py](sync.py) uses that
dependence and exact integer elimination to test necessary conditions.
The order of assignment is free within each station.

| Position, picker, clock allowances | Duration alone | Additional geometry exclusions | Total | Among prior 82 | Also fit two separate locations |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2 m, 1 ms, 1 µs | 20 | 3 | 23 | 1 | 20 |
| 0 m, 1 ms, exact clock | 20 | 13 | 33 | 9 | 21 |
| 5 m, 3 ms, 1 µs | 19 | 1 | 20 | 0 | 19 |
| 2 m, 1 ms, 10 ms | 17 | 0 | 17 | 0 | 16 |

Each setting includes 1 mm rounding and observed station displacement.
All 324 planted one-source cases stayed open, including missed
emissions. All 108 distant-source controls failed on duration alone.
For an optional numerical cross-check run
`python3 -I experiments/buoy-pairs/verify.py "$run" --lp` with SciPy 1.16.2.
It keeps horizontal coordinates in a five-variable linear program,
sharing the same intervals. It reproduced the 85 surviving assignments
checked and 2,169 rejected combinations in the three added exclusions
and the three single-pulse cases below.

The [last plan](https://github.com/weals-theater/whales2human/blob/0a6520dceb5b3529f265c4f9af3d9e06c2f5b264/experiments/buoy-pairs/witness-plan.md)
searched for synchronized fits. Two of the three T-3114 cases allow
two pulses from a stationary point. A separate agent checked all 16
arrivals by decimal square roots, with maximum absolute error 936 µs.
For the third, the additional common displacement search failed.
All 108 true single-pulse controls passed the one-pulse test.

## One pulse by hand

This shorter cross-check came after scoring. For an emission at
depth Z and a buoy at depth h let d and s be the direct and surface
ranges. The identity s² − d² = 4hZ gives

```text
Z = M Q,    M = (s+d)/2,    Q = (s−d)/(2h).
```

The sorted arrivals at that buoy must equal the sorted predicted
times within the same error even if the original order was reversed.
Write W for the error in metres per mark and g for the absolute gap.
Then Q lies between (cg−2W)/(2h) and (cg+2W)/(2h), clipped to [0,1].
The difference in mean arrival times times c estimates the difference
in M with error ≤2W. The emission time cancels.

Compare C with whichever of A or B has the smaller upper Q limit.
Here W = 2.001 + 1469.1 × 0.001001 = 3.4715691 m. For all three
pairs both M and Q are strictly larger at C. Their products cannot
be the same depth. Both strict orders hold in all three cases for
W below 6.334 m. To check this threshold take the smaller of half
the mean difference in metres and the W making the two Q limits
equal, then the minimum over pairs, rounding down.
The synchronized contradiction uses absolute times. The original
horizontal triangle test needs only the four local gaps.

## Source files

[S09 WhaleSonic](../../SOURCES.md#s09-whalesonic), Rychen et al.,
ETH Zürich 2026, [DOI](https://doi.org/10.3929/ethz-b-000722140),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The
[first plan](plan.md#selection) pins the four T-1469 TSVs. The
[timing guide](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/WhaleSonic_Data_README.md)
matched its S09 SHA-256. The GPS timing and position figures apply
to the drifting recorders. A 2 m allowance for the actual hydrophone
at the marked instant is a scenario. It need not cover sampling,
mounting and propagation errors. The 1 ms pick allowance is separate.

We extracted navigation by HTTP ranges for the six covered dates.
Only five [original files](../s09-3of4-pace-archives.sha256) enter
the synchronized check, one each on 24 December, 2 and 11 January
and both on 4 January. [tracks.py](tracks.py)
pins the extracted arrays, with ABCD then xyz columns in little-endian
float64, one row per second, up to the shortest column. Column lengths
differ by one second on 11 January. All 160 available T-1469 snapshots
from those files matched exactly. With the five local HDF5 files
use `python3 -I experiments/buoy-pairs/tracks.py /path/to/Recordings "$run"`
in place of the `--remote` line. The script also accepts local packed
arrays in this format named as the HDF5 files plus `.f64`.
Rounding is to nearest mm before
centering. In 15/108 pairs at least one buoy moved between the two
sampled seconds, by at most 103 mm. We did not hash the complete
multigigabyte recordings, repick peaks or redistribute audio.
