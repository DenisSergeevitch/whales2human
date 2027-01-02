# A delay inequality for two receiver depths in layered water

29 December 2026 UTC. This is a retrospective, conditional test of the
[two candidate arrivals](plan.md) in the D28 recording. All times
were known before deriving the inequality. The envelope deliberately
includes the largest and smallest gaps across different measurements,
even when those did not occur together. The test only needs one deeper
receiver and one shallower receiver. It never uses buoy A.

## The claim

Take a point emission at depth z>0 in a stationary isotropic half-space
with a flat surface. Speed depends only on depth y and stays between
1450 and 1500 m/s **everywhere**. We assume no obstacles. We need no
bound on the speed gradient, range, receiver orientation or source depth.
The direct time is the infimum of travel time over water paths.
The second is the infimum over water paths that touch the surface.
Paths may turn. If either arrival is missing and a later arrival takes
its place, the result need not apply.

| Quantity | Allowed observation or assumption |
|---|---:|
| Shallow receiver S, depth at its direct arrival | positive and at most 10.96 m |
| Deeper receiver L, depth at its own direct arrival | 17.74 to 20.76 m |
| Earlier direct arrival at L by at least | 60.000 ms |
| Gap at S at least | 7.706 ms |
| Gap at L at most | 8.634 ms |
| Error at each timestamp, including clock error | ±0.500 ms |
| Receiver speed between arrivals | at most 5 m/s |

**There is no joint solution.** Even after error and motion allowances
the deeper receiver needs a static gap greater than 10.03 ms. Its
permitted gap is less than 9.67 ms. The two measured gaps need not
have the same bias. The result applies separately to B with D, and C
with D in [the complete roster](gaps.tsv).
Each individual comparison is conditional on the four times being
correctly assigned. This table does not supply independent trials.

The horizontal minimization below shares an idea with
[astandrik's work](https://github.com/DenisSergeevitch/whales2human/pull/4581).
A preliminary local calculation bounded range and then vertical
separation. Here we compare the common water layers crossed on both
routes. This avoids inferring range and allows much larger pick errors
at this speed contrast. [Exact numerical checks](layers.py) use rational
inequalities. No fit to a chosen speed profile enters the proof.

## 1. Units and fixed endpoints

Freeze each receiver at its own direct arrival. Travel time through
the surface changes by at most displacement divided by 1450, by
appending a straight underwater segment in either direction. A true
moving gap G therefore gives a fixed-receiver gap between
`(1−5/1450)G` and `(1+5/1450)G`.

Use 1500 times seconds as the unit of travel cost, so that one
millisecond costs 1.5. Write n(y)=1500/c(y), between 1 and M=30/29.
Let T and E denote the fixed direct and through-surface costs, g=E−T.
The stated observations imply

```
T_S − T_L ≥ 88.5,     g_S ≥ 10.02,     g_L < 1.5 × 9.67 .
```

Write h and l for the shallow and deep receiver depths respectively.
We first show that the minimal vertical history through the surface to S has
horizontal slowness below P=0.9285 in these units.

## 2. A path with a prescribed depth history

Take a rectifiable depth history H from z to the receiver. Keep its
vertical motion but freely redistribute horizontal travel of net length
r along that history, including pauses. Projection and convexity allow
all horizontal advance to be forward along one axis. Integrals over H
use vertical variation |dy| with multiplicity. Write q_p=√(n²−p²).
The least cost for that history is

```
F_H(r) = max over 0 ≤ p ≤ inf_H n of   p r + ∫_H q_p .         (1)
```

Cauchy–Schwarz gives the lower bound on every segment. For p below
the endpoint of the allowed interval, advance horizontally by p/q_p per
unit of vertical variation. This realizes equality whenever

```
r = R_H(p) := ∫_H p/q_p,   with cost W_H(p) := ∫_H n²/q_p .
```

R_H increases continuously from zero for nonzero vertical variation.
If the desired r exceeds the limiting advance, take p up to the
endpoint and spend the remaining horizontal distance at a visited depth
of slowness arbitrarily close to its infimum. This attains the bound as
an infimum. For zero vertical variation use only the horizontal segment.
Layer values at a jump may affect a horizontal segment. The argument
requires only bounded measurable slowness with well-defined path
integrals. We allow horizontal travel in the closed half-space,
including its boundary. The first path is the unrestricted minimum
in travel time (or infimum). A constrained ray branch with a selected
angle of reflection need not achieve the surface infimum.

For any receiver write D for the monotone vertical interval joining
the endpoints and J for two traversals of [0,min(z,receiver depth)].
Every direct history contains D in vertical variation. A history
touching the surface contains D+J. This follows by crossing each
intermediate depth on the way to an endpoint or on the way to and
from zero. Thus when the maximizer of the minimal history D or D+J is
below 1, (1) at that same p gives a lower bound for **every** competing history,
equal to the cost of the minimal one. So that minimal history is optimal
even in the presence of possible dives to faster layers.

## 3. The shallow ray cannot be nearly horizontal

In this section use r, D, J for S. Suppose first that the maximizer
t for D+J is at least 1. This implies r≥R_{D+J}(1−) by the left
derivative in (1). We have E_S≤F_{D+J}, while every direct history
costs at least r+∫_D q_1. Therefore

```
10.02 ≤ g_S ≤ (t−1)r + 21.92 √(M²−t²).
```

For r≤255 the right side is at most M√(255²+21.92²)−255 < 10.02.
So **r>255** would be required. We will derive a contradictory upper
bound, allowing even a direct path that visits an extra fast layer.

Choose a direct history H with F_H≤T_S+η for arbitrarily small η>0.
Insert J at the shallower endpoint and reoptimize horizontal movement.
Let p maximize (1) on H+J. Comparing both histories at this p gives

```
10.02 − η ≤ F_{H+J} − F_H ≤ ∫_J q_p ≤ 21.92 √(M²−p²).
```

At P the last bound is less than 10.00. Hence p<P for all sufficiently
small η. Now r=R_H(p)+R_J(p), with p>0 as r>255. By (1) on H,

```
T_S+η ≥ p r + ∫_D q_p + ∫_{H−D} q_p .
```

Here H−D means **excess vertical variation** over the monotone
interval. The last integral is at least
`(1−p²)(r−R_D(p)−R_J(p))/p` because q_p²≥1−p².
Conversely, traverse D with advance R_D(p) and cover any remaining
distance horizontally at cost at most M per metre, giving

```
T_S ≤ p r + ∫_D q_p + (M−p)(r−R_D(p)).
```

Combining and using 1−Mp>0 yields

```
r ≤ R_D(p) + [(1−p²)/(1−Mp)] R_J(p) + pη/(1−Mp).
```

The coefficient of R_J increases up to P (derivative numerator
M−2p+Mp²>0) and there is below 3.5. Let η tend to zero to get
`r ≤ R_D(P) + 3.5 R_J(P)`. For 1<n≤M the following two pointwise
bounds hold, with a divergent right side understood at 1.

```
      P/q_P ≤ 0.54/q_1
3.5 × P/q_P ≤ 0.54/q_1 + 5.2
```

For the first, q_1/q_P increases with n. For the second,
[layers.py](layers.py) partitions [1,M] into 16 equal closed
intervals. On each, bound the left side at its lower endpoint and
the right side at its upper endpoint. All 16 inequalities hold
strictly by rational comparisons of squared quantities. Integrating,

```
r ≤ 0.54 R_{D+J}(1−) + 21.92 × 5.2 ≤ 0.54 r + 113.984.
```

This implies r<248, contradicting r>255. Consequently the maximizing
t of D+J is below 1. Section 2 now proves E_S=F_{D+J}. Evaluating the
direct lower bound at t gives `10.02 ≤ g_S ≤ ∫_J q_t`. As before,
this forces t<P. This last argument also covers r=0.

## 4. Comparing the layers at the two receivers

For 1≤n≤M, t≤P we have q_t>0.371 and n²/q_t<2.7. For the latter
take t=P and check the endpoints of n, since the only interior
critical point can be a minimum.

The shallow through-surface route at t costs E_S=W_{D+J}(t).
Hence `2.7(z+h) ≥ E_S ≥ 88.5+10.02`, so z>l. Removing the two
shallow legs [0,h] and [0,l] leaves precisely the deeper direct
vertical interval [l,z]. Together the removed legs cost at most
2.7(h+l)≤85.644. Thus

```
W_[l,z](t) ≥ E_S − 85.644 > T_L .
```

If the horizontal range at L were at least `R_[l,z](t)`, (1) at t
would imply `T_L≥W_[l,z](t)`. Therefore its range is strictly smaller,
and the deeper monotone direct route has maximizing u<t. This
also rules out the degenerate t=0 case under our assumptions. At u
the deeper direct cost attains the universal lower bound. Evaluating every
through-surface history at L at the same u gives

```
g_L ≥ 2∫_0^l q_u ≥ 2∫_0^l q_t
    ≥ g_S + 2(l−h) × 0.371
    ≥ 10.02 + 2(17.74−10.96) × 0.371 > 1.5 × 10.03 .
```

This contradicts the allowed deep gap. The conclusion concerns **the
two specified first arrivals**, conditional on the assumptions. A
rough or moving surface, lateral variation, a different path, a missed
first arrival, unrelated events or a wrong link between buoys may all
escape this test. A single emitter making multiple pulses is possible.
The argument supplies no animal count and no behavioral label.

## Local evidence and limits

Three [later profiles](README.md#original-data) from the D28 file span roughly 1459.4 to
1476.9 m/s over the depths sampled, collectively about 1 to 197 m.
They motivate the wider 1450–1500 envelope without establishing it at
unmeasured places or times. Depth intervals and ±0.5 ms are sensitivity
assumptions. In particular a highly precise local peak does not imply
a physical onset is known to that precision. The data are from
[Rychen and colleagues, WhaleSonic](https://doi.org/10.3929/ethz-b-000722140).
The measurements, proof and interpretation here are our own.
