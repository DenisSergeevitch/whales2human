# Can one continuously attached emitter explain every positive credit?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory

[#3489](https://github.com/DenisSergeevitch/whales2human/pull/3489)
allows a separate emission point for every click. Its direct
example brings the receivers within 19 cm. Can the 70 credited
emissions instead come from **one point at a constant displacement
from tag a**, with metres between receivers at all times?
Can close approaches be forced even with free sources?

Related [#3437](https://github.com/DenisSergeevitch/whales2human/pull/3437)
requires one direct source for *all* the marks and frees the
spacing, clocks and pairing. [#3389](https://github.com/DenisSergeevitch/whales2human/pull/3389)
uses a long range floor. [#774](https://github.com/DenisSergeevitch/whales2human/pull/774)
studies local wearer compatibility and
[#3201](https://github.com/DenisSergeevitch/whales2human/pull/3201)
checks runs of switches. [#3461](https://github.com/DenisSergeevitch/whales2human/pull/3461)
permits distant sources. Here only the 16 positively credited
series share a moving source. Keep all other pairs as simultaneous
constraints on the same two receiver trajectories.

All data and the main outcomes of #3489 have been seen. Direct
travel needs at least 3.068932 m of focal radius and 3.128591 m
suffices with free points. One tag-a reflection allows 1.702667 m.
The three-metre question changes with the clock. The critical
2186/2473 link aligns only the two starts, by construction.
These choices are informed by those results. We have not fitted
the attached model or calculated the new bounds on continuous
spacing. One spent date, 31 March 2015 off Dominica, overlapping
S01. No independent split or listener outcome. Removing that day
leaves nothing. This is a feasibility test. No attachment history,
body length, hearing, animal count or behavior is inferred.

## Decision

Use the fixed #3435 clock for every test. Write m for a lower
bound on simultaneous separation throughout the trajectories, R
for a maximum distance from source to a at emission. Both in metres.
Test these claims in order and report each separately.

1. For R = 5 and all direct, a single emitter translating with
   tag a can fit with m ≥ 8. For R = 3 and just the retained
   tag-a mark on 2186 replaced by a surface echo, it can fit with
   m ≥ 4. In either case keep all 226 pairs. Report the achieved
   lower spacing even if short of target and compare a necessary
   upper spacing bound from every focal mark. Seek the largest
   achievable m, without claiming optimality from solver output.
   These round numbers challenge the near-collision examples.
   They are assumptions, with no body-size interpretation.
2. For R = 3.13 and all direct (just above the successful free-point
   example), predict that m ≥ 4 is impossible even allowing free
   points. Test a necessary **future separation** bound from
   indices 138–140 of #3489. Compare the best single focal bound.
   Also try an attached fit with m ≥ 4 here. Failure of either
   method settles nothing. The prior free-point example at 3.128591 m
   remains valid without a lower spacing demand.

Accept compatibility only with a verified example. Accept
impossibility only with a strict certified upper bound below
the required spacing. Keep unresolved cases visible. Each fit
may use its own receiver tracks, displacement, time adjustments
and emission times. Keep unsuccessful search choices and any
post hoc extensions separate.

## Fixed inputs and selection

Follow [the #3489 plan](https://github.com/weals-theater/whales2human/blob/94a569d4fa62cdae78d0cd297020fe1efc5901e7/experiments/focal-radius/plan.md).
Check all four SHA-256 digests before scoring.

```text
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  s19a.csv
61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b  pairs.csv
3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371  sw15_090aprh10.mat
277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8  sw15_090bprh10.mat
```

DSWP and Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
aab40e2, @lemonleks [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
986269c links, both link only. Header line one. Within S19A
sw090a/b keep links unique both ways with (Tag, REC, Bout)
matching 2173 and 2460 respectively. Add successive positive
finite ICIs to TsTo through nClicks or the first invalid interval.
Match elapsed times from series starts within 1 ms inclusive,
unique both ways. Exclude either mark within 1 ms inclusive of
a mark on another row on its tag anywhere in the deployment.
Order pairs by a line and click, indexing from zero. Require
226 pairs on 42 links. The 70 pairs on 16 a lines with Focal
numerically 1 must come from the common source in a construction.
Require zero positive b lines, leave all other labels open.

Use Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) v2
p and fs, CC BY 4.0. Pressure sample zero is local zero. Check
every 10 Hz sample within 1 m, starting one sample before
floor((earliest retained local mark in ms − 0.5)/100) and
ending one after ceil((latest + 0.5)/100) inclusive on each tag.
[Clock from #3435](https://github.com/weals-theater/whales2human/blob/040a3c047a858c3852bb7d16f4c18787f28b107a/experiments/common-tag-clock/results.txt),
Marques and the tag teams [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
Tag a is physical time, convert b local t by b + qt in ms.

```text
b = 29786908090383526662348837183541179206057099/20545125743756161823323224537000000000
q = 205450067768625183022964074073/205451257437561618233232245370
```

Allow ±0.5 ms per local mark, inclusive for exclusions, strict for
fits. Straight propagation in water at c = 1500 m/s, or a single
flat-surface image for the one specified a echo. In that case the
earlier direct arrival may go unmarked. No completeness assumption.
Both receivers and the attached source stay strictly submerged,
with speed ≤ v = 5 m/s and acceleration magnitude ≤ 2 m/s².
Continuous receiver separation between m and 20 m. Require motion
bounds on an interval covering all emissions, receipts and pressure
samples. The focal source S(t) = A(t)+d has **one constant vector d
in world coordinates** throughout that interval with 0 < |d| ≤ R.
This is one restrictive model of translation, without rotation.
The 156 uncredited pairs may use separate free submerged points
with no common motion constraint. All emissions distinct.

## Necessary upper bounds on m

Use seconds and metres below. At an actual focal a arrival, let h
be the maximum b minus a gap, the nominal converted gap plus
0.0005(1+q). The a range is at most R/(1−v/c). Add the b range
and allow b motion back to that a time. This gives

    m ≤ 2R/(1−v/c) + c h + v|h|.

Minimize over all positive marks. This applies with arbitrary focal
origins within R. For a bound at **nominal** a time add 2v·0.0005.

For the future bound, let X be the simultaneous relative position
of the two receivers. Its acceleration norm is at most a = 4 m/s².
Take nominal a times of indices 138, 139, 140 (lines 2185–2187)
as −s, 0, t by a common translation. Use the nominal upper bounds
U and V at the first and last from the preceding paragraph. At
the middle mark let g be the nominal converted b minus a gap.

    |X(0)| ≥ L = (c−v)(|g|−0.0005(1+q)) − 2v·0.0005.

Check L > 0. For any u > 0 with t+u inside the pressure span,
let n and y be unit directions of X(0) and X(t+u). If the
latter vanishes the spacing fails immediately. With T = s+t,
any p ≥ 0 gives an upper bound on m by bounding
y·X(t+u)+p n·X(0) from above and subtracting pL.

Linear interpolation for X(0) uses weights t/T, s/T on the
endpoints and the negative acceleration kernel K(w), with
K(w) = (s+w)t/T on [−s,0] and s(t−w)/T on [0,t].
Extrapolating to t+u uses weights −u/T, 1+u/T and the positive
kernel (s+w)u/T on [−s,t], then t+u−w to the right.
Thus an upper bound valid for every angle between n and y is

    (U+a s²/2) |p t n − u y| / T
    + V |p s n + (T+u) y| / T
    + a ∫[0,t] |u(s+w)y − p s(t−w)n| dw / T
    + a u²/2 − p L.

Use rational u and p. The integrand is convex in w. Its
trapezoidal sum on any rational subdivision bounds the integral
from above. Each squared norm is affine in the unknown cosine.
Replace each square root of z with (r + z/r)/2 for any rational
r > 0. The maximum of the resulting affine bound lies at one
of the two cosine endpoints. Verify both exactly. Optimizing
the free proof parameters and subdivision only tightens valid
inequalities. Report the parameters and bound. No inference
from inability to cross a threshold by this method.

## Construction and verification

Search for rational uniform cubic B-splines with common grid,
step 250, 100 or 50 ms, using the weights
((1−x)³, 4−6x²+3x³, 1+3x+3x²−3x³, x³)/6 on [0,1].
Use positive depth controls, first and second vector differences
divided by step and step squared inside the motion limits, and
corresponding controls within 20 m. To verify the spacing floor
it suffices that a common projection of relative controls be ≥ m,
or check the squared distance by exact polynomial subdivision.
Choice of controls, optimizer and displacement is free.

For a credited emission at rational e, check the signs of
c(r−e)−|receiver(r)−S(e)| at both ends of each permitted arrival
window in physical time. Require a strict negative then a strict
positive. Speed below sound gives a unique receipt in each window.
For each free point use the #3489 construction. Pick corrected times
inside the windows. For receiving positions P, Q there (negate the
a depth in P for the specified reflection), require H = |Q−P| >
c times the absolute gap. Place the source on segment PQ at distance
(H−c gap)/2 from P, using b minus a. Require positive depth.
Compute the common emission by subtracting that distance divided by
c from a time. Enclose lengths within 0.000001 m for checks.
Verify every condition without solver tolerances. Check the new
inequality on a synthetic trajectory. Independently reconstruct the
field examples and re-evaluate the critical exclusions.
