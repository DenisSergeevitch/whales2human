# Replaying the focal distance test

T-3489 · [#3489](https://github.com/DenisSergeevitch/whales2human/pull/3489)
· @weals-theater with OpenAI Codex · 26 December 2026

[Result and limits](../../theories/current/focal-radius.md) ·
[First plan](https://github.com/weals-theater/whales2human/blob/94a569d4fa62cdae78d0cd297020fe1efc5901e7/experiments/focal-radius/plan.md) ·
[Clock extension recorded after the primary score](https://github.com/weals-theater/whales2human/blob/b4aba2313276147af9ecce6aaf04caf54b3dfc0c/experiments/focal-radius/clocks.md)

## Data and credit

Use the same four files as [#3461](https://github.com/DenisSergeevitch/whales2human/pull/3461)
and the published [#3435 time map](https://github.com/weals-theater/whales2human/blob/040a3c047a858c3852bb7d16f4c18787f28b107a/experiments/common-tag-clock/results.txt).
Place files unchanged in a separate directory D. The four SHA-256
digests and both exact clock constants are in [the plan](plan.md).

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

The time map uses a fifth source. The file itself is needed only
for the clock extension. Its SHA-256 is in [clocks.md](clocks.md).

* **clall.txt** from “Related Files” in Tiago A. Marques'
  [2024 supplement at f35af43](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd)
  on sperm whale cue rates. [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
  following @lazarevtill in [#429](https://github.com/DenisSergeevitch/whales2human/pull/429).
  Credit the field and annotation teams including the Dominica Sperm
  Whale Project. Only `sss` and `tag` for sw15_090a/b enter calibration.
  Separate terms unclear. No detection records included.

One optional known example needs
[2173-third.json from #3461](https://github.com/weals-theater/whales2human/blob/f89ff0d8b9ff25d1fa967fe09b124a5efebc2501/experiments/direct-worlds/2173-third.json).
Save it in D. [shared_name.py](shared_name.py) checks the digest.
Only constructed trajectories and assignments from that file enter.
No script downloads inputs or executes external notebooks.

## Replay

The reference environment used Python 3.12.16, NumPy 2.3.5 and
SciPy 1.17.0. Leave assertions enabled. Set D to an absolute path.
From the repository root run the first block for the primary result.

```bash
set -eo pipefail
cd experiments/focal-radius
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c witnesses.sha256
python3 -B test_radius.py -v
python3 -B lower.py "$D" | diff -u lower.txt -
python3 -B verify.py "$D" | diff -u upper.txt -
python3 -B audit.py "$D" | diff -u audit.txt -
```

Expect five checked digests, six passing [synthetic tests](test_radius.py)
and no differences. The tests cover a parabola attaining the chord
allowance, shift direction, direct versus reflected ranges, a source
above the surface, timing corrections, a synthetic trajectory with
an acceleration violation after perturbation, clock ties and the
one-hour cutoff. A one-pair synthetic test originally triggered an
empty minimum in the gap diagnostic. A lone emission now has no gap
to report. Field counts and bounds were unchanged.

From the same directory, repeat the extension and the separate
common-name comparison as desired.

```bash
python3 -B sensitivity.py "$D" | diff -u sensitivity.txt -
python3 -B clock_audit.py "$D" | diff -u clock_audit.txt -
python3 -B shared_name.py "$D" "$D/2173-third.json" | diff -u shared_name.txt -
```

Expect no differences. Verification uses no optimizer. To regenerate
all five suggestions as well, keep the same environment.

```bash
T=$(mktemp -d)
python3 -B search.py "$D" "$T/primary"
for f in direct.json echo.json; do cmp "$f" "$T/primary/$f"; done
python3 -B sensitivity.py "$D" "$T/maps"
for f in shift.json block6.json block9.json; do cmp "$f" "$T/maps/$f"; done
```

The reference build gives byte matches. Other solvers can suggest
different paths. Verification of the saved examples is independent
of regenerating them. A failed search would leave a radius open.

## Data reduction

[sample.py](sample.py) adapts the [#3461 reader](https://github.com/weals-theater/whales2human/blob/f89ff0d8b9ff25d1fa967fe09b124a5efebc2501/experiments/direct-worlds/sample.py)
to the second sw090 excerpt only. All data refer to 31 March 2015,
a previously studied date overlapping S01. Count the header as
line one. Click ordinals and pair indices in the output start at
zero. Indices follow a-line then original click order.

Start with 282 and 283 marks on the linked series. There are 238
unique elapsed matches. Twelve fail the neighbor test, leaving
226 pairs, 42 series links and 1,149 pressure readings per tag.
Tag a has 16 positive focal series containing 70 retained pairs.
The positive set for b is empty. No new pairing, pulse extraction,
caller assignment or recording-coverage inference enters the test.
A post hoc diagnostic in [lower.txt](lower.txt) prints every
candidate edge under the elapsed rule on 2186/2473, before any
uniqueness or neighbor check. The only edge is (0, 0).

## Necessary distances

See [the plan](plan.md#lower-bound-on-r) for the formulas.
[lower.py](lower.py) computes each lower bound in millimetres.
It rescales times and distances by common denominators before
iterating over ordered triples. The lower bound on the weighted
endpoint term is the smallest G. Once the residual after subtracting
the acceleration allowance falls below this, increasing the second
gap cannot yield a positive contribution. Deleting a link outside
the winning triple leaves that inequality in place and cannot
increase the maximum. The separate implementation checks all 42
whole-link deletions directly.

The three rows of [the main result](lower.txt) give the single-mark,
speed and chord bounds in metres. Numbers are rounded to nearest
for display. Comparisons and intercept bisection use fractions.
The same chord wins when b may take an arbitrarily longer path
and a stays direct. Changing a to a reflection on the sole retained
pair of 2186 removes only that target from the direct lower screen.

For the post hoc scale calculation, let M be the peak separation
shortfall in metres at R = 3 m. The chord allowance changes by
s t times the change in the acceleration cap. Increasing the local
error by one second would, at the current signs, shrink the
shortfall at rate 2c(1+q)+4v in m/s. Differentiate the target L
and the two G values. The script checks that the signs persist
through the small change used. The output reports the zero of
that one inequality for each parameter, holding the other fixed.

## Sufficient distances

For each of [direct.json](direct.json), [echo.json](echo.json)
and the three additional clock examples, controls are signed
integer micrometres (x, z_a, z_b). Use two spatial coordinates,
positive depth down. Positions have controls (−x, z_a) and (x, z_b).
[geometry.py](geometry.py) starts the common 250 ms grid at the
floor of the earliest converted pressure time in steps. At grid
index k from that origin use controls k through k+3 with the
[planned cubic weights](plan.md#upper-bound-and-one-changed-ray).
The last needed k is the floor of the latest pressure time in
steps relative to that origin.

Move each focal a time 499 μs earlier and b time 499 μs later
in local units. For other pairs use opposite changes of the same
maximum size, shrinking the converted gap as close to zero as
possible without crossing it. For [echo.json](echo.json) negate
the a depth at reception for the retained mark on 2186 only.
The earlier direct arrival need not be marked. Keep the actual
pressure and motion constraints on the real tag.

[verify.py](verify.py) checks all pressure samples and positive
depth. Cubic positions and their first two derivatives are convex
combinations of controls and the corresponding scaled differences.
This bounds motion and simultaneous separation continuously.
A separate diagnostic records an upper bound on separation at
one close approach among the grid times. No minimum separation
is assumed. For each pair the proof uses a segment from the
possibly mirrored first receiver to the second at their chosen
reception times. If its length H exceeds the magnitude of the
range difference cd, place the source at distance (H−cd)/2
along it. Require positive source depth also for the reflection.
The two ranges differ by exactly cd, so one emission gives both
chosen arrivals. Sound outruns tag motion, making each arrival
unique for its ray type.

The calculation encloses each square root to one nanometre for
lengths. The inferred emission intervals must be disjoint and
inside the trajectory span. The source-to-a distance at emission
can exceed its direct range at reception by at most v/c times
that range. [upper.txt](upper.txt) rounds these sufficient bounds
up to the next micrometre. The click positions can differ even
within one focal series. No times or receiver tracks need to be
shared **between** the two fits.

[search.py](search.py) supplied the controls. The linear program
minimizes a proposed radius with small penalties on motion and
depth error. Inscribed polygons bound norms. A chosen horizontal
sign switches at 29,132 s for direct examples. In the reflected
example the sign stays fixed and the depth sum gives the lower
distance on 2186. These restrictions help find examples and never
enter an exclusion. Both primary searches succeeded at 250 ms.
No finer grid was required.

## Clock and common-name checks

[calibrate.py](calibrate.py) adapts the [#3435 estimator](https://github.com/weals-theater/whales2human/blob/040a3c047a858c3852bb7d16f4c18787f28b107a/experiments/common-tag-clock/calibration.py).
It uses integer ticks and exact median slopes on detections outside
both target windows. [sensitivity.py](sensitivity.py) checks the
full clock, tries one common shift and evaluates all omissions.
Only the shift, omission 6 and omissions 9/10 survive the direct
lower bound at 3 m. The last two use the same map. Each distinct
survivor yielded a valid construction. [sensitivity.txt](sensitivity.txt)
gives every omission with the range of changes at the 226 b marks.
The published clock and these alternatives can include changes
in propagation. None is a separate synchronization measurement.

[audit.py](audit.py) reads the primary pins and constants from
[plan.md](plan.md). It independently rebuilds the pairs, checks
all triples by adding a quadratic to the endpoints and evaluates
the splines by de Boor recursion. In 75-digit decimal arithmetic
it reconstructs the points and compares travel times on both
tags, then measures distance from the real tag at emission.
The calculated direct arrival on 2186 in the reflected example
is an additional diagnostic. [clock_audit.py](clock_audit.py)
uses the separate [#3435 recount](https://github.com/weals-theater/whales2human/blob/040a3c047a858c3852bb7d16f4c18787f28b107a/experiments/common-tag-clock/audit.py)
with a sliding lag window and repeats the lower and upper checks
under each distinct alternative. See [audit.txt](audit.txt) and
[clock_audit.txt](clock_audit.txt).

The [known comparison](shared_name.txt) was found while checking
#3461, independently of this radius test. Keep the direct and
third source coordinates and the two receiver tracks from its
last example. Start from its use_B set, overwrite 2173–2176
with ABBA or BABA, assign 2190 to B, 2191 to A and 2184 to A
or C. [shared_name.py](shared_name.py) checks that all focal
series stay with A. It checks equal squared distances to the
alternative sources on the supporting control points throughout
each ±0.469 ms window. Their difference is affine in receiver
position, so this equality holds throughout the window. Intersect
the two emission intervals after rounding their bounds inward to
nanometre precision in distance units. Strict monotonicity gives
exactly the same arrival times for all four assignments. Emissions
are distinct and series assigned to one source do not overlap at
emission. All direct reception ranges are between 1 and 2 km.
This comparison imposes no proximity condition.
