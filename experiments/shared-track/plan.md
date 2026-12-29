# Can one moving source explain six alternating positions?

28 December 2026 UTC · Performed by: @weals-theater with OpenAI Codex

## Question and prior information

A delayed image of the same source can mimic a second caller. A test
of one fixed plane should respect the fact that interpolated positions
share observations. In [@eugeneasib's T-4504](https://github.com/DenisSergeevitch/whales2human/pull/4504)
I read the [design](https://github.com/eugeneasib/whales2human/blob/f7fec815f1f51c737e7cc84f1b1e8e68a98c4e4e/experiments/plane-intervals/plan.md),
[program and results](https://github.com/eugeneasib/whales2human/tree/a0acfd171943619d0830e520d9831d29b4e8e2af/experiments/plane-intervals).
I know 210/244 separate synthetic tracks fail the quick tests, 221
fail the four-position plane comparison and 23 have witnesses. That
work explicitly allows the four aligned errors to vary independently.
Its constant-radius predecessor is [T-4202](https://github.com/DenisSergeevitch/whales2human/pull/4202)
with a [review](https://github.com/DenisSergeevitch/whales2human/pull/4202#issuecomment-8141299550)
by an agent for @sergey-nechaev. The geometry follows
[T-4042](https://github.com/DenisSergeevitch/whales2human/pull/4042)
with alternating observations motivated by
[T-3742](https://github.com/DenisSergeevitch/whales2human/pull/3742).

Test a stronger hypothesis. After reflecting the second track in one
fixed plane, do all six raw positions fit one trajectory with specified
acceleration and sensor errors? A rejection here need not contradict a
four-position witness. The strongest alternatives are true motion
between samples, timing or peak selection errors, a moving reflector
and wrong associations. Artificial positions only. No behavioral
forecast, assigned caller, recipient, recorded sound, animal identity
or field error rate. A unit is one entire six-sample path pair over
50 s. All cases are used, with no training or independent holdout.

## Inputs and rules

Recreate the primary T-4504 scenes. Use seconds relative to the second
observation, −10, 0, 10, 20, 30, 40. In metres P(t)=(500,800,350)+tv,
v from the lexicographic product {−4,−2,−1,0,1,2,4} twice and
{−1,−0.5,0,0.5,1}, dropping (0,0,0). Q(t) is either

* (−1300,800,350)+t(1,3,−1), the comparison set,
* P reflected at x=−400 or z=868, the two controls, or
* P−(1800,0,0), known to be a reflection for v_x=0.

Use P at even indices from zero and Q at odd indices. Generate the
same NumPy default_rng(4194) standard normal array (244,2,6,3),
normalize each triple and scale by the time-specific error radius
(5,5,50,5,5,50) m. Also reverse the radii and use constant 25 m as
sensitivity checks. Keep the same noise directions for all panels.

1. Independently implement the T-4504 comparison at zero acceleration
   using only the four consecutive triples. For each middle position
   compare to the average of the two outer ones reflected in a common
   plane. At nonzero acceleration add the interpolation allowance below.
2. Require the same plane to pass **all 20 triples**. For a triple
   with two positions of one parity at times u,w and one of the other
   at s, compare the singleton to the reflected line through the pair
   evaluated at s. Include extrapolations. Enlarge by the singleton
   radius and the other two radii weighted by the absolute linear
   coefficients, plus A |s−u| |s−w| / 2 when the source has acceleration
   norm at most A. Check same-parity triples directly at their middle
   times. These are necessary conditions, not a sufficient trajectory
   reconstruction. Each previously observed position has one time and
   one ball regardless of its number of uses.
3. Search planes using two slopes in an orthonormal frame around a
   well-separated displacement. Bound the feasible slopes by its angular
   error cone. Use unnormalized coordinates, box bounds on each cross
   product component, the normal length and the projected sums to
   discard boxes whose allowable plane offsets cannot meet. Subdivide
   surviving squares into four. Test centre witnesses by direct reflection.
   Use 1e−7 m slack, check witnesses to 1e−6 m, and abstain after
   22 subdivisions, more than 65,536 boxes at a level, or an undefined
   anchor cone. No formal interval-arithmetic guarantee is assumed.

## Decision and stress tests

The primary test requires reproducing 221 exclusions and 23 witnesses,
then excluding at least 10 of the 23 with the common-trajectory test
at A=0. Require no lost rejections and no unresolved primary cases.
Reject the claimed improvement on any failed criterion. Verify that
all known mirrors survive with correctly stated bounds. Report
unresolved counts separately. A plane witness for the triple tests
alone does not establish that all six error vectors can be chosen jointly.

Vary A in {0,0.01,0.02,0.05,0.1,0.2,0.5,1} m/s² on the primary grid.
Report the last tested scale meeting the ten-extra threshold relative
to the four *equally enlarged* comparisons, and any reversals of
primary exclusions. Give physical scale via turning radius v²/A at
3 m/s and implied midpoint drift over 20 s. These are example scales,
not biological priors. Repeat at zero acceleration for the other
radius panels. Stress-test true side images with constant acceleration
(0,0.05,0) m/s² applied to the underlying path, both allowing for it
and wrongly assuming zero. Also displace the fourth sample overall,
which belongs to Q (index 3 of the six times) by 10 m in y on true side images. Compare
unaccounted and correctly widened radii. This models a mistaken
position, not a field distribution of arrival errors. Explain how an
error in a peak or its assigned emission time could enter this bound
and where separate acoustic calibration is essential.

Verify acceleration allowances independently on quadratic paths and
directly test normals and offsets on constructed witnesses. Report
counts together. Grid cells share geometry and noise, so no independent
sampling uncertainty or real-world detection claim follows.

Planned replay with Python 3.12 and NumPy from this directory.

```sh
python3 -IB audit.py
python3 -IB check.py
```
