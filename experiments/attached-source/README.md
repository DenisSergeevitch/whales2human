# Replaying the constant-displacement test

T-3495 · [#3495](https://github.com/DenisSergeevitch/whales2human/pull/3495)
· @weals-theater with OpenAI Codex · 26 December 2026

[Result and limits](../../theories/current/attached-source.md) ·
[Upper bounds](bounds.txt) · [Fits](results.txt) ·
[Independent calculations](audit.txt)

The [first plan](https://github.com/weals-theater/whales2human/blob/c2c4ac00c9afe52c6ac8739b0a59ab8a26a6e948/experiments/attached-source/plan.md)
follows [#3489](https://github.com/DenisSergeevitch/whales2human/pull/3489).
The [inverse question](https://github.com/weals-theater/whales2human/blob/393626eebfabb0e2e961dcf2bb0271d9e3050a97/experiments/attached-source/inverse.md)
came after the main results. The [fourth-mark test](https://github.com/weals-theater/whales2human/blob/b418571744a6d084f93c443354532c6eb3ee47ad/experiments/attached-source/return.md)
came after a first sideways turn at a radius of 3.327516 m.
All three use the same previously examined date.

## External files and credit

Save these four unchanged files in a separate directory D. The
[plan](plan.md#fixed-inputs-and-selection) pins the four SHA-256
digests and both exact constants of the [#3435 clock](https://github.com/weals-theater/whales2human/blob/040a3c047a858c3852bb7d16f4c18787f28b107a/experiments/common-tag-clock/results.txt).
This test uses the published map. No clock refit.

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

[sample.py](sample.py) reuses the [#3489 selection](https://github.com/weals-theater/whales2human/blob/99c058c455bc1409ce493e8b448cba0212bd98f2/experiments/focal-radius/sample.py).
All input marks and depth readings come from sw090a/b, 31 March
2015 off Dominica, overlapping S01. A and B denote tag positions.
Count the header as line one. Use tag-a line 2173 and b line 2460
as keys to the tag, recording and bout. Of 282 and 283 marks on
the 42 links, 238 pairs match uniquely by elapsed time. Twelve
pairs fail the deployment-wide neighbor veto. Keep all 226 remaining
pairs. Original click ordinals and the pair indices start at zero,
in a-line then click order. The only candidate on 2186/2473 is
(0, 0) even before the veto. Treat all positive a credits jointly,
70 pairs on 16 series. No b credit is positive.

## Commands

Reference build with Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0.
Set D to the absolute input directory and start at the repository
root. Keep assertions enabled. No program downloads data.

```bash
set -eo pipefail
cd experiments/attached-source
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c witnesses.sha256
python3 -B test_attached.py -v
python3 -B bounds.py "$D" | diff -u bounds.txt -
python3 -B verify.py "$D" | diff -u results.txt -
python3 -B audit.py "$D" | diff -u audit.txt -
python3 -B draw.py "$D" | diff -u geometry.svg -
```

Expect five verified digests, five passing tests and no differences.
The [tests](test_attached.py) cover a path switching acceleration
at a known extremum of the proof, 80 planted vector paths with
and without a later constraint, a spacing violation inside an
interval, direct and reflected geometry, and a translating source
with a deliberate displacement error. The [plot](geometry.svg) shows
the last direct construction near 2186. The lines are sampled for
display only.

To regenerate the proposals as well, continue in the same directory.

```bash
T=$(mktemp -d)
python3 -B search.py "$D" "$T/examples"
for f in direct.json echo.json inverse.json; do cmp "$f" "$T/examples/$f"; done
python3 -B turn.py "$D" "$T/examples"
for f in turn.json attached.json; do cmp "$f" "$T/examples/$f"; done
python3 -B dual.py "$D"
```

Allow several minutes. The reference solver reproduces the five
files byte for byte. Expect one unsuccessful proposal at 3.13 m.
Different solver builds may suggest different paths or proof
parameters. All decisive checks on the saved examples and proof
parameters work without an optimizer.

## Necessary limits

[bounds.py](bounds.py) uses rational arithmetic. Its distances
and times are metres and seconds. Define D as the length of
X = B−A at a common time. For an actual direct pair let δ be
the b minus a reception gap. The a travel time is at most
R/(c−v) for a source within R of a at emission, since a can
move away at speed v. Add the two ranges and allow b motion by
v|δ| to get the bound on D at the actual a arrival. Use the
largest permitted δ because cδ+v|δ| increases with δ.
Minimize this upper bound over the credited pairs to get the
single-mark limit on guaranteed spacing. Add 2v times 0.5 ms
for the nominal a-time version. For the lower bound at the
uncredited mark subtract the same allowance from the smallest
possible absolute travel difference times (c−v).

### Why a later instant can rule out the path

The [first plan](plan.md#necessary-upper-bounds-on-m) gives the
full formula. Take nominal a times −s, 0, t of pairs 138, 139, 140.
At the endpoints use upper bounds U, V on D. At zero use lower
bound L. Let n point along X at zero and y along X at t+u.
The latter time lies inside both pressure windows. For p ≥ 0,

    D(t+u) ≤ y·X(t+u) + p n·X(0) − p L.

Write each X as the straight line through X(−s) and X(t) plus
the effect of relative acceleration. For an impulse at time w,
the position response at r is max(0, r−w). Subtract its linear
interpolant through the same endpoints. This gives the signed
kernels in the plan. Combine the two vector coefficients **before**
taking each norm. Use U and V at the endpoints and 4 m/s² as the
acceleration cap under the integral. This step retains the fact
that one acceleration history must explain both positions.

The two vectors can form **any angle**. For angle θ the squared norm
of a n + b y is a² + b² + 2ab cos θ.
The cosine in the output merely picks a rational approximation
to each length for use in the inequality √z ≤ (r+z/r)/2.
Choose r as the next multiple of 10⁻¹⁰ strictly above the length
at that trial cosine. Integrate using 256 equal trapezoids per
indicated interval. Convexity of the norm of a linear function
makes this an upper bound. The resulting expression is affine
in the true cosine. Both values at −1 and +1 must fall below a
proposed spacing to exclude it. The larger endpoint bounds all
intermediate angles. Printed upper bounds round outward.

### Two follow-ups

With constant d, at a nominal endpoint the same comparison
bounds |X−d| by U−R or V−R. Indeed, the b range is at most
c times the a travel time plus cδ. Add v times the a travel
time to bring the real a receiver forward from emission, v|δ|
for b and the nominal timing allowance. The [inverse proof](inverse.md)
uses a **single** vector d for both endpoints, adding R|p n+y|
once. Its orientation is unconstrained. This is stronger than
using two unrelated balls about the receivers. All radius
coefficients remain nonnegative. An exclusion covers every
smaller radius as well.

The [fourth-mark proof](return.md) includes the next credited
start, index 143. With a free vector z = α n + β y, extend
the functional to include −z·X at that later time and allow its
known upper distance. [dual.py](dual.py) tries numerical values
for the multipliers, horizon and trial cosine. A search near the
three-mark thresholds and a separate run at 3.20 m both returned
multipliers α and β close to zero. At 3.20 m with fixed d we
verify an upper spacing of 4.561358 m using zero and 4.567659 m
using (−0.001, 0.0006). Neither excludes 4 m. These are upper
bounds only. We have no proof that a fourth mark can never help.

## Sufficient examples

[verify.py](verify.py) uses physical milliseconds and millimetres.
Every example is a possible geometry under the stated error and
motion constraints. It supplies one continuous trajectory per tag.
A and the credited source share the same velocity and acceleration
at all times. The vector from A to the source never rotates, even
when the velocity direction changes. No measured orientation was
used. Each example chooses its own tracks and emissions.

| File | R in m | Step in ms | Geometry |
| --- | ---: | ---: | --- |
| [direct.json](direct.json) | 5 | 250 | One horizontal axis, direct |
| [echo.json](echo.json) | 3 | 250 | One horizontal axis, a reflection on 2186 |
| [inverse.json](inverse.json) | 3.446071 | 250 | First inverse fit, direct |
| [turn.json](turn.json) | 3.327516 | 250 | First sideways fit, direct |
| [attached.json](attached.json) | 3.231044 | 100 | Refined sideways fit, direct |

Read each control in integer micrometres as (x, zₐ, zᵦ) with y = 0
or (x, y, zₐ, zᵦ). The tag controls are (−x, −y, zₐ) and
(x, y, zᵦ). Positive depth points down. Add (offset_um, 0, 0)
to each first-tag control to obtain the source. The first cubic
interval starts at the step boundary at or before the earliest
converted pressure time. At interval k from there, combine controls
k through k+3 by the [cubic weights](plan.md#construction-and-verification).
[geometry.py](geometry.py) defines the grid and free-pair corrections.

The spline values, velocities and accelerations are convex
combinations of the corresponding controls or scaled differences.
Check depth signs, every pressure sample, both vector derivative
limits and the maximum simultaneous distance. A single coordinate
proves the minimum spacing in the first three examples. For the
last two, convert each relative cubic to four Bézier controls.
Project them onto the curve's midpoint direction. If each projected
length reaches 4 m, the entire piece passes. Otherwise bisect up
to eight levels. Use integer dot products and squared norms, with
a separate sign check.

For each credited pair the checker proposes a rational emission
time e by solving backward from each endpoint of each local window
of ±0.499 ms. Six iterations give estimates of two possible emission
intervals. Round the midpoint of their intersection to 10⁻⁸ ms.
Only the following check decides. At both receivers evaluate

    c(r−e) − |receiver(r) − S(e)|

at the two converted endpoint times r. Require strictly negative
then strictly positive. These signs certify one exact receipt in
each window because tag speed is below sound speed. The smallest
sign margin in the last example exceeds 0.6 mm in range units.

For each other pair move local times by opposite amounts of at
most 0.499 ms to shrink the gap toward zero without reversing it.
Use the source point on the segment between the receiver positions
at those adjusted times, as in [#3489](https://github.com/weals-theater/whales2human/blob/99c058c455bc1409ce493e8b448cba0212bd98f2/experiments/focal-radius/README.md).
Only in the echo example reflect the first endpoint across the
surface for the retained 2186 pair. The earlier direct arrival
can be missing. Check the triangle inequality strictly, positive
source depth and disjoint emission intervals for all 226 pairs.
Square roots of lengths are enclosed to one nanometre. No solver
tolerance enters the checks.

## Search history and separate check

[search.py](search.py) uses a linear program with polygons inside
speed, acceleration and range limits. It estimates emission by
subtracting flight time at a trial distance. It maximizes a
horizontal spacing floor in the first two fits, then tries the
tight 3.13 m direct case. That unsuccessful search has no force
as an exclusion. The last run minimizes the source distance
with a horizontal spacing floor of 4.00001 m.

[turn.py](turn.py) starts with the depth controls of the echo
example and solves **direct** geometry. It permits a second
horizontal coordinate locally. A smooth proposed angle near
the pass sets the direction for linear spacing constraints.
Later iterations take directions from the previous fit. The
first pass used 24 faces and 20 mm padding, then four updates
used 48 faces and 15 mm. The first sideways result missed the
target band of 0.15 m. After the fourth-mark plan, resampling
the controls at 100 ms and two updates gave 3.306045 m. Adapting
the support directions on both sides of the encounter gave
3.236566 m in three more updates. Four final updates at 64 faces
and 8.5 mm padding gave 3.231044 m. These numerical choices affect
the examples only. Small changes in paths or timing could remove
a fit.

[audit.py](audit.py) separately reads the pins and clock from
the first plan, rebuilds all matches and checks the inequalities
in 75-digit decimal arithmetic. It derives kernels directly from
unit impulses and upper-bounds their average norm by the root of
the integrated squared norm on each of 1,024 subdivisions. It
uses a tangent to the resulting concave function of the cosine.
The numbers differ slightly from the rational calculation and
give the same exclusions. It evaluates trajectories by de Boor
recursion, bounds minimum spacing by subdividing chords with an
acceleration allowance and solves propagation both backward and
forward. Its own emission choices use the same paths. See
[audit.txt](audit.txt) for the checks on all five examples.
