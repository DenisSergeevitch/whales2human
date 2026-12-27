# Replaying the shared arrival times

T-3461 · [#3461](https://github.com/DenisSergeevitch/whales2human/pull/3461)
· @weals-theater with OpenAI Codex · 26 December 2026

[Result and limitations](../../theories/current/direct-worlds.md) ·
[First plan](https://github.com/weals-theater/whales2human/blob/1f40b9eebd492abc9aa0df96c76952680ac11971/experiments/direct-worlds/plan.md) ·
[Extension recorded after the primary score](https://github.com/weals-theater/whales2human/blob/09d486f379f10e0888806a2864ebc2a5d9cad80a/experiments/direct-worlds/third.md) ·
[Exact checks](results.txt) · [Independent calculation](audit.txt)

## External inputs

Put four unmodified files in a separate directory D. The [plan](plan.md)
pins all four SHA-256 digests and the exact affine map from
[#3435](https://github.com/DenisSergeevitch/whales2human/pull/3435).
This work reads the published constants only, without repeating
that calibration or using new recordings.

* **s19a.csv** from the Dominica Sperm Whale Project and Maor
  Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026),
  [S19A](../../SOURCES.md#s19a-retagged-deployment).
  Rename the [retagged CSV at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  Separate rights unclear. Link only.
* **pairs.csv** from @lemonleks'
  [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074),
  [links at 986269c](https://github.com/lemonleks/whales2human/blob/986269cf39559b823b2d07670f07982158bcd7b7/tools/coda-pairs.csv).
  Keep LF endings. Link only.
* **sw15_090aprh10.mat** and **sw15_090bprh10.mat** from Ellen
  Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian
  Beedholm, Stacy DeRuiter and Peter Teglberg Madsen (2024),
  [S06](../../SOURCES.md#s06-depth-and-posture),
  [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Only p and fs. The controls below are constructed paths constrained
  by the pressure readings. No raw records distributed.
* The time map uses [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
  Marques' 2024 supplement at f35af43 and the tag teams including
  DSWP. Its [source and procedure](https://github.com/weals-theater/whales2human/blob/040a3c047a858c3852bb7d16f4c18787f28b107a/experiments/common-tag-clock/README.md)
  use detections outside both excerpts. It may include travel-time
  changes. No hardware synchronization is assumed established.

All rows come from one spent group, sw090a/b on 31 March 2015,
also covered by S01. The first pair of line numbers in each row
is a key to tag, recording and bout on both views. Counts of
pressure samples are per tag.

| Key | Linked rows | Marks a / b | Unique elapsed matches | Lost to neighbors | Used | Pressure samples |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2092/2377 | 34 | 173 / 174 | 160 | 4 | 156 | 1,385 |
| 2173/2460 | 42 | 282 / 283 | 238 | 12 | 226 | 1,149 |

## Commands

Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0 in the reference run.
Set D to an absolute path and run from the repository root.
Leave assertions enabled. The LP solver is unnecessary for verification.

```bash
set -eo pipefail
cd experiments/direct-worlds
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c witnesses.sha256
python3 -B test_worlds.py -v
python3 -B proof.py "$D" | diff -u results.txt -
python3 -B audit.py "$D" | diff -u audit.txt -
```

Expect three checksums, seven passing tests and no differences.
The first four tests cover known arrivals, a single-source conflict,
the wrong label, visible overlap, a nested one-mark row, speed,
acceleration, separation and a reflected ray. Three further tests
check an exact boundary of the exclusion, a planted third source
with a perturbed control, and the illustrative extra receiver.

To reconstruct the numerical suggestions from the recorded choices,
run the following in the same directory. Other solver builds may
give different proposals. A solver status has no role in the verdict.

```bash
T=$(mktemp -d)
python3 -B search.py "$D" "$T/proposed"
for f in 2092.json 2173.json 2173-third.json
do
    cmp "$f" "$T/proposed/$f"
done
```

## How the certificates work

[sample.py](sample.py) adapts the [#3435 reader](https://github.com/weals-theater/whales2human/blob/040a3c047a858c3852bb7d16f4c18787f28b107a/experiments/common-tag-clock/sample.py).
Each direct-path exclusion multiplies the two allowable intervals
by a common positive integer, clearing denominators. The maximum
gap is between disjoint emission-interval estimates in physical
milliseconds. For robustness, delete all retained marks from one
link at a time while keeping the other matches. Click indices in
the output start at zero. Row numbers count the header as one.

[proof.py](proof.py) uses mm and ms. Each JSON file names the tag-a
lines assigned to B under ABAB and both source positions in mm.
The reflected lists index the retained pairs on each receiver
in tag-a line and click order. The extension adds C on 2184/2471.
The final array lists x, y and positive downward z in tenths of a
micrometre, by tag and then increasing control index. These digits
encode rational proposals. They convey no measurement precision.

Both tracks use a common physical grid. The first piece starts
at the grid point at or before the earliest converted pressure
sample. Include the piece containing the latest sample. Four
successive controls define each piece. Measure separation on all
corresponding controls, which bounds the norm between knots too.
Check every selected pressure sample, first and second derivative
control, allowed time window and actual marked range. For a
distance in mm, take integer square root after multiplying its
square by 10¹² and rounding down. The resulting integer and its
successor bound the range in nanometres. Keep the inner endpoints
of the two emission intervals and round their midpoint in units
of one nanometre of travel, ties to even. Check strict inclusion
and bisect to recover every arrival.

**The equality test uses no floating point tolerance.** For two
candidate ray origins U and V, the difference in squared ranges
at receiver position P is

```text
|P−U|² − |P−V|² = |U|² − |V|² − 2 P·(U−V).
```

It is affine in P. If it vanishes on every relevant control, it
vanishes throughout the piece. Use the origin with negative depth
for a reflected ray. Repeat for each mark, receiver and direct
assignment against the single-source origin. The bound on speed
makes each arrival unique. The same times satisfy all accounts.
The two excerpts have separate geometries. The extension refits
the second geometry before holding it fixed across five accounts.

| Construction | Source coordinates (m) | Required y/z for B versus direct A | B versus image of A |
| --- | --- | ---: | ---: |
| First | A (−436, −900, 16), B (−436, 900, 16) | 0 | −4/225 |
| Second | A (−1000, 0, 601.5), B (−1000, −598.5, 60) | −19/21 | 21/19 |

In the extension C is (−1000, 360.9, 481.2). Its plane with A has
y/z = 1/3. These ratios apply only on the pieces needed for the
respective substitutions. Source coordinates are local idealizations.

**After scoring**, we checked a perturbation of the sources only.
At a fixed time a displacement of 40 mm changes range by at most
40 mm even for a surface image. Holding emission times and receivers
fixed, the arrival can move by at most 40/(1500−5) physical ms.
After conversion by the slower clock rate that is still below
every remaining time allowance. The range, source depth and
source separation margins also pass. This preserves feasibility
inside the error boxes. Exact equality across accounts can be lost.

[audit.py](audit.py) separately parses the plan, rematches integer
times and sweeps nearby rows. It uses 75-digit decimal intervals,
de Boor recursion and fixed-point iteration for arrivals, then
compares the selected emission times across accounts. It checks
the planes by integer dot products, independently of the recursive
calculation. It also counts the unused Focal credits as a post hoc
challenge. Both implementations are by this contributor.

## How we found the examples

[search.py](search.py) is exploratory. Choose the ray lists,
directions and row labels by hand. Fit controls in metres on the
250 ms physical grid with opposite x coordinates for the tags.
On a required plane replace y by a multiple of z. Linearize slant
range at zero horizontal coordinates and the preceding pressure
reading. Minimize the peak absolute residual in metres plus 0.01
times each of the depth error, speed and acceleration budgets in
SI units, plus 0.0001 times the projected separation budget.
Apply component limits in the code and check true norms afterward.
Round each constrained depth to a multiple of the denominator in
its y/z ratio so that the rational coordinates stay on the plane.

* Early searches on 500 ms grids produced separate direct fits
  with time corrections below 0.155 and 0.251 ms. Simply adding
  the #3435 ray choices in the second gave a failed proposal
  with a linearized residual of 3.038 m. Varying the angle or
  swapping the two directions was insufficient there. Separate
  source directions for the reflected and direct models then
  produced a shared-track fit with errors below 0.445 ms and
  different time corrections between accounts.
* **Stronger condition after seeing these fits.** Require exact
  equality throughout each timing interval even between single
  and double sources. The first attempted fit with ±800 m and
  25 m source depth in the first excerpt exceeded the acceleration
  limit. We stopped that search and changed to the listed geometry.
  In the second, forcing the earlier ray choices onto the planes
  failed at 500 and 250 ms. We moved the reflection to the other
  series on 2168/2169 and used tag a for every reflection. The
  first relaxed fit reached a 2.055 m/s² control bound and failed
  certification. We tightened the component limits. The listed
  fit passes. A second fit with source x = −980 m also passed at
  0.4753 ms. No position, label or ray count is claimed optimal.
* **Extension.** After recording [the extra test](third.md), the
  first candidate plane y/z = 1/7 for the five clicks failed the
  numerical search. The next, y/z = 1/3, passes every exact check.
  The initial 2173 example remains separate.
* The original synthetic speed test modified aliased copies of a
  control. We corrected the fixture before scoring. In the separate
  audit an initial tick scale did not represent every printed decimal,
  so we required exact integer conversion at 10²⁴ ticks per ms.
  We also hardened the convergence check to reject an exhausted
  iteration loop. Neither fix changed the sample or the verdict.
