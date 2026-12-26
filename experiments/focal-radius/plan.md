# How close must a focal click be to the tag?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory

[#3461](https://github.com/DenisSergeevitch/whales2human/pull/3461)
constructs identical arrival times on one spent sw090 date.
Its sources are about a kilometre from the receivers. Can
**every positive tag-a focal credit** in the second excerpt be
reconciled with a source close to that tag at emission? Can one
potential echo on an uncredited series change the answer?

[#774](https://github.com/DenisSergeevitch/whales2human/pull/774)
and [#726](https://github.com/DenisSergeevitch/whales2human/pull/726)
use timing references to check missing credits. [#640](https://github.com/DenisSergeevitch/whales2human/pull/640),
[#3193](https://github.com/DenisSergeevitch/whales2human/pull/3193)
and [#3201](https://github.com/DenisSergeevitch/whales2human/pull/3201)
test switches in opposite directions. Here only one tag has positive
credits. Use their upper bounds on the distance between receivers
**on both sides** of an uncredited arrival. Acceleration limits the
separation that can be hidden in between. Construct whole trajectories
to test the converse. A link to a different emitter may contradict
the credits even if all credited links agree by themselves.

## What has been seen

The [#3461 inputs](https://github.com/weals-theater/whales2human/blob/1f40b9eebd492abc9aa0df96c76952680ac11971/experiments/direct-worlds/plan.md)
and #3435 clock are known. We saw all lags, depth examples and
16 tag-a focal links among 42. In particular, 2186 has one retained
pair with about 15 m extra travel to a, between positive credits
on 2185 and 2187. Rough interpolation puts a possible conflict near
3 m. This choice is informed by those data. No full radius bound
or near-tag fit has been scored. One previously studied day,
31 March 2015 off Dominica, overlapping S01. No split, behavioral
target, listener, power or replication claim. Leaving out the day
leaves no data. A feasible radius cannot confirm caller identity.

## Fixed sample and timing

Use the same four releases, verify SHA-256 before scoring.

```text
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  s19a.csv
61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b  pairs.csv
3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371  sw15_090aprh10.mat
277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8  sw15_090bprh10.mat
```

DSWP and Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
aab40e2. @lemonleks [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
links 986269c. Both link only. Header line one. Unique links both
ways within S19A sw090a/b matching (Tag, REC, Bout) on both sides
with lines 2173/2460. From TsTo add successive positive finite ICIs
up to nClicks or the first failed interval. Match elapsed time from
row start within 1 ms inclusive, unique both ways. Veto either mark
within 1 ms inclusive of another row on its tag, deployment-wide.
Use all 226 pairs on 42 links. Every retained pair on an a line
with Focal numerically 1 must have its emission point within R of
tag a **at emission time**. Check 16 such links and zero positive
b links or stop. Treat all other credits as unknown. No pooling
with the first excerpt, which has no positive credits on these links.

Use Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) v2,
CC BY 4.0. Check p at 10 Hz with sample zero at local zero, from
one sample before floor((earliest mark in ms − 0.5)/100) to one
after ceil((latest mark + 0.5)/100) on each tag, inclusive.
For fits agree with every sample within 1 m. Keep both sensors
strictly below the surface and within 20 m of each other at common
times over the trajectories. Limit each receiver to v = 5 m/s
and acceleration magnitude a = 2 m/s². Straight travel at c = 1500
m/s, optionally one fixed flat-surface reflection. Use the
[#3435 map](https://github.com/weals-theater/whales2human/blob/040a3c047a858c3852bb7d16f4c18787f28b107a/experiments/common-tag-clock/results.txt)
from Marques and the tag teams [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
A is physical time, B time t maps to b + qt, in ms.

```text
b = 29786908090383526662348837183541179206057099/20545125743756161823323224537000000000
q = 205450067768625183022964074073/205451257437561618233232245370
```

Each local time may change by up to µ = 0.5 ms. Use closed
endpoints for exclusions and stay strictly inside for examples.
Distinct emission for each pair. Allow a free point for every
emission, even within a credited series. No requirement that the
points trace one body. Exclusion applies even to this generous
model. A successful construction establishes only compatibility
of the distance conditions. No pulse identity, orientation, level,
continuity of the sound source or complete marking is assumed.

## Lower bound on R

Use metres and convert all times below to seconds. Let T be the
printed tag-a time, g the printed converted b minus a and
e = µ(1+q). Write D(T) for the receiver separation at common
time T. Use every **direct** pair as a lower bound

    L = max(0, (c−v) max(0, |g|−e) − 2vµ) ≤ D(T).

The separation of endpoints at reception must cover the travel
difference. Moving b back to the true a arrival costs at most
v times the absolute arrival difference. Then move both to T.
If the pair is focal and direct, its range to a is at most
R/(1−v/c) by tag motion during propagation. Its range to b
adds c times the true gap. Thus, writing h = g+e,

    D(T) ≤ 2R/(1−v/c) + G,     G = c h + v|h| + 2vµ.
    R ≥ max(0, −(c−v) h).

The second inequality uses nonnegative b range. For each target
j compare L_j to each focal upper bound i plus
2v |T_i−T_j|, including i=j. For every i < j < k in time with
i and k focal, also compare L_j to

    2R/(1−v/c) + (t G_i + s G_k)/(s+t) + a s t,

where s = T_j−T_i and t = T_k−T_j. Project relative position
onto the separation direction at j. The scalar second derivative
is bounded below by −2a. Add a times squared time for a convex
function and apply the chord inequality. No estimated second
derivative of the measured distance is needed. Take the maximum
required R over all inequalities and zero. Use rational arithmetic.
This is a necessary bound. Equality need not be attainable.

Report each class separately. Repeat with 1 ms error, with
independent additional converted b errors of ±0.15 ms at
µ = 0.5 ms (add to e only, motivated by #3435 block omissions)
and deleting each whole linked series one at a time at the main
settings. Also compute the least upward shift of b relaxing the
main lower bound to 3 m. Use an exact bracket ≤0.0001 ms by
bisection from 0 to 10 ms, reporting zero if already met or
unsupported if still failing at 10 ms. Each difference L_j minus
a weighted G is nonincreasing because the steepest positive
slope of L is c−v, the smallest slope of G. This is a check of
the exclusion alone. It cannot establish that the shifted clock fits.

As a one-sided rival, let any b arrival take a path no shorter
than direct. Keep a direct. Then replace |g| in L by −g, since
only extra travel to a forces separation. G and the focal range
floor remain valid. Report this additional screen at the primary
settings. A separate agent suggested this extension before scoring.

## Upper bound and one changed ray

Seek a certified example for each of two accounts. The first
uses all direct paths. The second changes just the a arrival
on 2186 to a single surface reflection. The earlier direct
arrival may be unmarked. Do not alter or discard any link.
Repeat the lower bound in the second case omitting only this
target from the direct-path lower screen. Give the full
bounds and show the difference from dropping the link.

Fit rational cubic B-splines with a common physical grid, step
250, 100 or 50 ms. Use the weights of #3461. For parameter
u in [0,1] these are ((1−u)³, 4−6u²+3u³, 1+3u+3u²−3u³, u³)/6.
Positive depth controls, first and second vector differences
divided by step and step squared within the motion bounds,
corresponding controls within 20 m, every pressure knot checked.
Cover emission, reception and pressure times. Enforce every
constraint exactly, with no optimizer tolerance. Free choices of
knots, solver settings and admissible time corrections affect the
examples only. Failed searches imply nothing about feasibility.

For each proposed corrected pair with actual reception gap d,
let P and Q be sensor positions at reception. Negate P's depth
only for the specified reflected arrival. Require H = |Q−P| >
c |d|. Place the source on segment PQ at range (H−cd)/2 from
P. This gives exactly the required two travel times by subtraction.
Require strict positive source depth, distinct implied emission
times and source distance from the real a receiver at emission
within R on every focal pair. It suffices to bound that distance
by (1+v/c)(H−cd)/2 on a direct pair. Use rational enclosures for
H within 0.000001 m. Independently check the key exclusions and
all examples. Test synthetic bounds including a parabolic path,
sign of clock shifts and a direct versus reflected example.

## Decision

Predict that 3 m fails under direct travel but passes with the
change at 2186, and 5 m admits a direct example. The 3 m challenge
lies between the 1 and 5 m scales of #774. None is a measured body
dimension. Report verdicts for all three radii. Seek a bracket
narrower than 0.5 m around the direct threshold. An exclusion
needs a strict lower bound above the challenge. Compatibility
needs a certified example at or below it. Otherwise leave it open.
No attribution, hearing, recruitment or new discovery follows.
