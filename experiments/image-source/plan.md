# Could one stationary emitter generate both time paths?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory counterexample

## What if the second path is a reflection?

[#3335](https://github.com/DenisSergeevitch/whales2human/pull/3335)
fits all 382 paired clicks on two curves with no movement of
the marks at 6 ms/s. [#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342)
tests relationships between series. [#3345](https://github.com/DenisSergeevitch/whales2human/pull/3345)
and [#3349](https://github.com/DenisSergeevitch/whales2human/pull/3349)
let partners change. Return to the fixed matches and ask if even
two *perfectly measured* curves require two physical emitters.
Related cautions include [#759](../../theories/current/braided-paths.md),
[#2895](https://github.com/DenisSergeevitch/whales2human/pull/2895)
on delayed copies and [#3301](https://github.com/DenisSergeevitch/whales2human/pull/3301)
on paths.

Construct one stationary source with one fixed ideal plane mirror,
one constant speed of propagation and two moving receivers. Keep
the same source, mirror, clock offset and receiver trajectories
through **both** conversations, including the intervening gap.
One distinct emission per pair. For each series use either its
direct arrivals on both tags or the single reflection on both.
Permit the missing ray, including direct arrivals, to go unmarked.
Identify the smallest number of such reflected pairs needed.
No known receiver positions, depths, heading, attachment, amplitude,
loss process, acceleration cap or independent record of missing
copies. This is an inverse problem with deliberately free geometry.
No forecast, behavior, assigned whale, hearing or progress claim.

## Fixed inputs and constants

Use [the same selection as #3335](https://github.com/weals-theater/whales2human/blob/b2a6e1e6253a5101b2be051c7d1896a185290125/experiments/path-count/plan.md).
One spent day (31 March 2015, overlaps S01), sw090a and sw090b
off Dominica. Assayag et al., [S19A](../../SOURCES.md#s19a-retagged-deployment)
at aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93. Header on line one.
Take every S19A link unique on both endpoints within that tag pair
from @lemonleks' #3074 at 986269cf39559b823b2d07670f07982158bcd7b7.
Require (Tag, REC, Bout) on each side as for lines 2092/2377 or
2173/2460. Read TsTo then add positive finite ICI1 onward in
seconds up to nClicks or before the first missing or invalid gap.
Match elapsed times from each row start within 1 ms inclusive,
unique within the two rows in both directions. Drop a pair if either
click lies within 1 ms inclusive of a different row on that tag over
the deployment. Retain every link with at least one pair. Stop
if counts differ from 34 / 156 and 42 / 226 series / pairs.

We know these lags and the old conflicts, and checked time ranges
before specifying geometry. The global raw B−A range is
[−1449770.6, −1449666.1148] ms. Subtract the center b of this
range from B. Let m=(A+B−b)/2, L=B−b−A. Then |L|≤M=52.2426 ms.
Use length units of one millisecond's travel. Put the stationary
source at (J,0) and its image at (0,J+H), where J=2500 ms and
60≤H≤300 ms. The mirror is their perpendicular bisector. H exceeds
M. It is a common excess **mean** travel time. These constants
are chosen for an existence proof, without a range estimate.

## Falsifiable check and audit

The primary challenge is to separate **all emissions by at least
50 ms** with one common H under the construction below. This is
a declared stress test, not a physiological minimum. Give the full
closed set of H for 1, 10, 25, 50, 75 and 100 ms gaps g separately
for each conversation and jointly. Find the largest feasible whole
g from 1 to 200 ms, reporting if capped or none. For each listed
feasible g and that largest g give the minimum number of reflected
pairs in a feasible fit. One gap per unordered click pair including
within series and across conversations. Never identify two marks
as copies of a single emission. Previously unscored.

A binary variable x_i for each series chooses direct (0) or
reflected (1). For every assigned click the emission time is
m−J−x_i H. A pair of clicks from series i,j with differences
d in midpoint and e in lag requires both

    |d−(x_i−x_j)H| ≥ g
    |e| ≤ .006 |d| if x_i = x_j.

These are clauses on at most two labels. Partition the H range
at every boundary ±d±g inside it. Test points and open segments
exactly with integer or rational arithmetic. Solve by components,
minimizing the count of clicks on reflected series. Cross-check
feasibility intervals independently by two-literal satisfiability.
For a primary joint witness, minimize reflected pairs, then H,
then the label vector in increasing A line order with 0 first.
If 50 fails, give the same diagnostic at the largest feasible
joint g. Do not change the verdict.

For each curve linearly interpolate L(m) between assigned marks
and use constant tails. For receiver sign σ = −1,+1 respectively,
invert t=m+σ L(m)/2 for each path at the same reception time.
Set distances to the source and image to J+xH+σ L(m)/2.
Prove a continuous trajectory satisfying both, with speed bound
strictly below propagation speed, by contraction on the ball of
radius √2 M around zero. Reflect B across the line through both
points to guarantee separated positions. Check both distances at
all assigned reception times and both reconstructed emission times
to within 0.000001 ms numerically. Preserve failure if geometric or
independent checks fail. A success gives a counterexample to source
identification under these assumptions. A failure excludes only
this family. No likelihood comparison or new encounter.
