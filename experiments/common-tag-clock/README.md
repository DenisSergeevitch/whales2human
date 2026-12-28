# One time map for two close receivers

T-3435 · [#3435](https://github.com/DenisSergeevitch/whales2human/pull/3435)
· @weals-theater with OpenAI Codex · 26 December 2026

[Question, result and limits](../../theories/current/common-tag-clock.md) ·
[Plan before scoring](https://github.com/weals-theater/whales2human/blob/83a5998d2733cfc47509dce939c6c71e2d5afa63/experiments/common-tag-clock/plan.md) ·
[Exact checks](results.txt) · [Whole-series omissions](bounds.txt) ·
[Separate implementation](audit.txt)

## Inputs and credit

Put five unchanged files in an external directory `D`. All five
SHA-256 digests in the [plan](plan.md) are checked before scoring.
No program downloads data or runs third-party analysis code.

* **clall.txt** from “Related Files” in Tiago A. Marques'
  [2024 supplement at f35af43](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd)
  on sperm whale cue rates. [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
  following @lazarevtill in [#429](https://github.com/DenisSergeevitch/whales2human/pull/429).
  Credit the field and annotation teams including the Dominica Sperm
  Whale Project. Only `sss` and `tag` for sw15_090a/b enter calibration.
  Separate terms unclear. No detection records included.
* **s19a.csv** from DSWP and Maor Assayag, Shane Gero, Orr Paradise and
  Roee Diamant (2026), [S19A](../../SOURCES.md#s19a-retagged-deployment).
  Save the [retagged CSV at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  under this shorter name. Separate terms unclear. Link only.
* **pairs.csv** from @lemonleks' [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074),
  [link table at 986269c](https://github.com/lemonleks/whales2human/blob/986269cf39559b823b2d07670f07982158bcd7b7/tools/coda-pairs.csv)
  derived from the same observations. Full file with LF line endings.
  Link only.
* **sw15_090aprh10.mat** and **sw15_090bprh10.mat** from Ellen Jacobs,
  Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm,
  Stacy DeRuiter and Peter Teglberg Madsen (2024),
  [S06](../../SOURCES.md#s06-depth-and-posture),
  [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Use `p` and `fs` only. The published controls describe constructed
  paths subject to a depth tolerance. No raw pressure tracks included.

All three views of each tag belong to one previously used date,
31 March 2015. The S19A marks overlap S01. The last two columns
are reference lines identifying the two sets of linked series. The
pressure windows use those same local clocks and retained marks.

| Tag | S429C intervals removed, local s inclusive | First S19A line key | Second S19A line key |
| --- | --- | ---: | ---: |
| sw15_090a | 12000–13000 and 28700–29600 | 2092 | 2173 |
| sw15_090b | 10500–11600 and 27200–28200 | 2377 | 2460 |

The deployment-wide neighbor rule excludes 4 of the first 160
unique elapsed matches and 12 of the next 238. No caller or wearer
assignment is made. All target links are held fixed, including for
the whole-series omission tests.

## Replay from the repository root

Use Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0 for the reference
environment. Set `D` to the absolute input directory. Keep assertions
enabled. The commands create a fresh output directory on each run.

```bash
set -eo pipefail
cd experiments/common-tag-clock
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
T=$(mktemp -d)
python3 -B test_clock.py -v
sha256sum -c witnesses.sha256
python3 -B checks.py "$D" "$T/bounds.txt" | diff -u results.txt -
cmp bounds.txt "$T/bounds.txt"
python3 -B audit.py "$D" | diff -u audit.txt -
```

Expect six passing [synthetic tests](test_clock.py), three checksums
and no differences. The tests ran before scoring. They cover an exact
planted clock with four qualifying blocks and no displaced support,
ties, duplicated and empty streams, the one-hour cutoff, direct and
reflected distances, a failed separation test, rate scaling, a knot
and an empty intercept intersection. Replay takes a few minutes on
one CPU. No optimizer is required.

## Reading the evidence

[calibration.py](calibration.py) uses integer time ticks then exact
rational medians. Each lag edge enters just the integer windows that
contain it. Windows with zero edges cannot pass. The `clock exact`
line gives the intercept in ms followed by the multiplier of local
B time. All six displaced origins undergo the same block construction
and selection as the nominal origin.

[sample.py](sample.py) adapts the [#3379 reader at b92e369b](https://github.com/weals-theater/whales2human/blob/b92e369b8631211bf3db907883e7d52ea55a030d/experiments/smooth-source/sample.py).
Count the CSV header as line one. Pair indices start at zero after
selection in order of A line then click position. Pressure sample
zero occurs at local time zero. Each pressure window adds one sample
at both ends to the window used in #3379. The code checks that the
calibration exclusions extend over 300 s beyond these windows.

[bounds.py](bounds.py) uses the [necessary inequality](plan.md#excluding-all-constant-offsets)
for any emission location. Round each square root up by at most
10⁻¹² in the numerator of U. For a surviving intersection check
the opposite rounding too. In [bounds.txt](bounds.txt), the first
column names the excluded A line, or `None` for the full sample.
The lower distance fails and the upper distance survives the necessary
test, both in mm. Each limiting pair is identified at the lower
distance by excerpt, zero-based index, A line and B line. No claim
of a feasible path at the upper distance follows.

[2092.json](2092.json), [2173.json](2173.json) and the post hoc
[2173-alt.json](2173-alt.json) give the reference A line, local step
in ms, stationary source depth in mm, bearing parameter n, reflected
indices on A then B and controls (radius, depth) in tenths of a mm.
The source has zero horizontal coordinates. The horizontal unit
vectors are (1, 0) for A and ((n²−1)/(n²+1), 2n/(n²+1)) for B.
Rays absent from the reflection lists are direct. The control order
and cubic basis follow [#3379](https://github.com/weals-theater/whales2human/blob/d42dc2e5a395ddc19c77fd975cdbbefe52a7d647/experiments/smooth-source/plan.md#continuous-bounds).

[checks.py](checks.py) checks both derivative bounds in physical time
and every pressure knot. Split the full reception span wherever either
track changes cubic piece. Check the four Bézier controls of each
relative position curve using its positions and derivatives at the
ends. This bounds separation between samples as well.

For each receiver, sound speed times converted arrival time minus
slant distance increases strictly since 1,500 m/s exceeds 5 m/s.
Bound each distance between successive integer nanometres. Intersect
the two inward emission intervals and take the midpoint rounded to
the nearest nanometre, ties to even. Reject an endpoint or duplicate.
Verify the true signs before squaring, then bisect each reception
to below 10⁻⁶ local ms. Print outward bounds for the certified
quantities. Gaps and intercepts are rounded to the nearest digit shown.

[audit.py](audit.py) shares only file pins with the first calculation.
It scans sorted lags at all 1,001 candidate centers, rebuilds pair
matches and neighbor exclusions in integer ticks and checks the 77
brackets and limiting indices with 80-digit decimal quadratic roots.
It evaluates splines by de Boor recursion, recovers Bézier controls
from four samples at thirds and uses the cosine rule. It checks both
distance types on the entire control polygon, all pressure readings
and derivative bounds, and recomputes the endpoint intersections,
distinct emission count and shortest gaps. It also repeats the
deletion checks. Both implementations are by the same contributor.

## Optional reconstruction of the three proposals

Run from the same directory with the same `T`.

```bash
python3 -B search.py "$D" "$T/proposals"
for f in *.json; do cmp "$f" "$T/proposals/$f"; done
```

[search.py](search.py) adapts [#3379's search](https://github.com/weals-theater/whales2human/blob/b92e369b8631211bf3db907883e7d52ea55a030d/experiments/smooth-source/search.py).
It linearizes the slant ranges near the reference radius and
interpolated pressure and constrains movement by inscribed octagons.
Minimize maximum absolute lag residual plus maximum depth error, both
in metres, plus the indicated penalty times the sum of peak speed and
acceleration bounds in SI units. Round controls to 0.1 mm. Different
optimizer builds can give other proposals. The rational checks decide.

| Example | Reference slant, m | Depth fraction | Radial freedom, ±m | Lag target, m | Penalty |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2092 | 1,000 | .025 | 8.8 | 1.42 | 2 |
| 2173 | 1,200 | .53 | 9.9 | 1.47 | .05 |
| 2173-alt | 1,200 | .53 | 9.964 | 1.295 | .05 |

The clock, mask, budgets and decision rule stayed frozen. Settings
and ray labels were chosen by hand with outcomes visible. Both main
examples use the first passing proposal at 500 ms. For 2173 the
15-return pattern of #3379 at fraction .70 failed in the initial
search. Allowing A reflections at the first 13 marks, with wider
radial freedom, gave fits at .53 and .55. Trials at .50, .52 and
.56 did not give fits under those settings. Failed proposals give no
exclusion.

**After scoring**, we checked the distance screen at the fitted
intercept per excerpt and applied block-deletion maps to the same
local controls, allowing new emission times. The first 2173 paths
were sensitive. A tighter lag target failed for those labels at
fractions .51 to .57 in .01 steps. We tried other reflection choices
at indices 14–41 and inspected small translations of B. The published
alternative adds B reflections at 14–20 and refits the controls once
at .53. No translation or refitting occurs across deletion maps.
The group check omits whole runs of votes separated by gaps of at
least one hour, refits the line and counts pairs whose outer emission
intervals are disjoint. It makes no fresh search for paths. No
optimality, independent replication or acquisition of new data is
claimed.
