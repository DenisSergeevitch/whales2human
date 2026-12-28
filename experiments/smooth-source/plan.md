# Can a single source fit both depth tracks without velocity jumps?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory
follow-up to [#3371](https://github.com/DenisSergeevitch/whales2human/pull/3371)

Both conversations on sw090a/b off Dominica, 31 March 2015,
are previously studied parts of one date (overlap S01). All
pressure and arrival data and the #3371 fits have been seen.
The smooth trajectory test has not been scored. No forecast,
listener, behavioral target, holdout, intervention or progress
claim. The decision is a feasibility claim, never a claim
that a particular caller or trajectory was observed.

Use the #3371 mask and exact input checks, clock shifts and pressure
windows. Test the two previously used conversations separately.
The piecewise linear #3371 witnesses pass on 156 and 226 paired
marks but allow near-instantaneous changes of velocity approaching
20 m/s. A bounded speed alone can conceal this. Ask if the same
marks admit a stationary source and two twice continuously
differentiable receivers with explicit acceleration bounds.

Keep #3371's fixed planar surface, fixed horizontal azimuth per tag,
distinct azimuths, arbitrary missing rays, independent direct or
single reflected ray at each arrival and distinct emissions with
no spacing floor. No drift. C=1500 m/s, µ=.5 ms, each pressure
knot within 1 m of measured S06 p on its own clock. Use every
100 ms knot from floor((first−µ)/100) through ceil((last+µ)/100)
in sample indices. Source depth positive and at most 1 km,
all reception slant ranges at most 2 km. The primary test requires
speed at most 5 m/s and acceleration at most 2 m/s². Repeat with
10 m/s and 10 m/s², changing no other limits. These are illustrative
budgets. No claim of biological calibration.

## Continuous bounds

Use cardinal cubic B-splines with uniform step H=500 or 250 ms.
Try the coarser grid first. Either grid can supply a witness.
For each tag use controls P_j=(horizontal radius, depth) in mm
from floor(first pressure time/H) to floor(last pressure time/H)+3.
Take all radii positive and all depths ≥1 mm. At t put i=floor(t/H)
and u=t/H−i. The point is the weighted sum of P_i through P_{i+3},
with weights

    ((1−u)³, 4−6u²+3u³, 1+3u+3u²−3u³, u³)/6.

The velocity is a convex combination of the first differences
divided by H with weights ((1−u)²/2, 1/2+u−u², u²/2).
The acceleration is a convex combination of the second differences
divided by H² with weights (1−u,u). Require every consecutive
difference and second difference to pass

    ‖P_{j+1}−P_j‖² ≤ (V H)²
    10⁶ ‖P_{j+2}−2P_{j+1}+P_j‖² ≤ (A H²)².

Here V is m/s, A is m/s². This certifies continuous-time bounds
including across knots. The control bounds are sufficient, so
failure of a search cannot establish physical impossibility.

## Acceptance

Use rational controls. Check every pressure value, both norm bounds,
positivity, range and source depth exactly. As in #3371, require
a distinct rational emission pathlength strictly within both
intervals from C(t−b)−√(ρ(t)²+(s±z(t))²) at t±µ. Check signs
before squaring and bisect to below 10⁻⁶ ms. Report peak certified
speed and acceleration bounds, pressure and time corrections,
source depth, ranges, minimum emission gap, ray counts and grid.
A pass requires every retained mark. Report inconclusive after
a timeout or unsuccessful search. No pooling, source identities,
animal counts or evidence for the probability of missing rays.

The search can use approximations, old ray labels and numerical
refinement. Acceptance always uses exact geometry. Check synthetic
curves, sign changes, internal knots and deliberate violations.
No raw pressure track needs to be distributed.

## Inputs and offsets

* Reuse the [#3350 input mask](https://github.com/weals-theater/whales2human/blob/0f1f2426e0425dfde6a5c85db05536c0c4431736/experiments/image-source/plan.md).
  [S19A](../../SOURCES.md#s19a-retagged-deployment) at aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93
  and @lemonleks' [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
  at 986269cf39559b823b2d07670f07982158bcd7b7. Header line one.
  Keep links unique at each endpoint within S19A sw090a/b.
  Require (Tag, REC, Bout) on A and B as for 2092/2377 in the
  first or 2173/2460 in the second. Start at TsTo seconds and add
  successive positive finite ICI1, ICI2, ... through nClicks or
  stop before first failed gap. Pair elapsed times from each
  row's own start within 1 ms inclusive, unique both ways.
  Drop a pair if either member is within 1 ms inclusive of
  another row on its tag across the deployment. Keep every
  remaining pair, no pulse, credit or overlap filter. Stop on
  count mismatch (34 series / 156 and 42 / 226).
* [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al.
  version 2, sw15_090aprh10.mat and sw15_090bprh10.mat. Check
  [file hashes](../pair-range.sha256), 10 Hz fs, finite 1-D p
  after squeezing. No angles. The 090b initial fault and both
  release exclusions in [tools/s06.py](../../tools/s06.md) are
  outside the target. Require all samples used after 3 s and
  before 36851 s for A and 32423 s for B, the earlier listed
  B cutoff. Abstain on any missing coverage in a conversation.
* As in the [original spatial test](https://github.com/weals-theater/whales2human/blob/7ac7fdf7e464e5b2c92471ebdc9ae4843d102553/experiments/receiver-motion/plan.md),
  set b_A=0 and b_B to the midpoint of the range of observed B−A
  per conversation. Subtract b to map local ms to common time.
  Pressure at k/10 s uses that recorder's local time.
* As a control, hold the ray type fixed through the conversation
  on each tag, including the all-direct case. The change in each
  travel distance then cannot exceed receiver movement. Count all
  unordered retained pairs violating
  |T_A−T_B| ≤ 4µ + (V/C)(|T_A|+|T_B|+4µ)
  where T_A and T_B are the two signed increments in ms in matching
  order. Report counts per speed, with a largest positive excess and
  A lines if nonzero (tie by increasing retained pair indices).
  Failure precludes constant ray labels for this source model.
  A pass in that control gives no witness.
