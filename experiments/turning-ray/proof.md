# A lower bound from rotating one endpoint

T-4890 · [Plan](plan.md) · [Numerical audit](README.md) · [Geometric controls](physics.py)

This develops the [contraction of T-4535](../two-clocks/proof.md#extension-to-horizontal-layers).
The change is to retain the time to the rotated point. In particular,
the proof does not exchange a time for a slant range.

## The metric

Assume an unobstructed horizontal slab and static isotropic sound
speed c(z) in [u,w]. Let T be the infimum of path time, scaled
by u so it has units of length. Put m=u/w. The scaled length
element is u/c(z) times Euclidean length. T is symmetric and
satisfies the triangle inequality by concatenation, even when
no minimizing ray is attained.

A and B are the two emission points and X a receiver. Write

    a=T(A,X), b=T(B,X), U=T(A,B).

Let x and R be their horizontal ranges to X, with difference of
bearings φ. Take any k in [0,1−cos φ]. When a range vanishes
set k=0. We claim

    U² ≥ (a−b)² + 2 m² k x R.                                      (1)

Let B′ lie at B's depth and horizontal range on A's azimuth
from X. Since a rotation about the vertical axis through X
preserves the path space and speed profile, **T(B′,X)=b**.
Hence T(A,B′) ≥ |a−b|. The same assertion for zero horizontal
range follows by choosing an arbitrary azimuth where necessary.

Let L be the horizontal separation of A and B. For L>0, rotate
and shrink the horizontal part of each A-to-B path about A by
the factor λ=|x−R|/L to end at B′. Keep the entire depth history.
At each parameter value write h for absolute horizontal speed,
v for signed vertical speed and d=u/c(z). The scaled length
element is the Euclidean norm of the two components

    d sqrt(λ² h² + v²),     d sqrt(1−λ²) h.

The integral of the first is at least T(A,B′), and that of the
second is at least m sqrt(1−λ²) L. The norm of the integrals
cannot exceed the integral of the norm. Square and take the
infimum over paths. Now L²−(x−R)²=2(1−cos φ)xR gives (1).
For L=0 or either range zero the triangle inequality suffices.
There is no restriction on vertical reversals.

An independent derivation uses the
[energy comparison of T-4581](https://github.com/astandrik/whales2human/blob/ba81d717d7cf7430d7615e17b1657f4a7a7af9c7/experiments/layered-clock/proof.md).
In our units the infimum of the energy on [0,1] is the squared
distance, by constant acoustic speed parametrization and
Cauchy–Schwarz. For any fixed depth history the least horizontal
energy at displacement L is L² divided by the integral of
(c/u)². The minimizer distributes horizontal velocity in proportion
to (c/u)². Reducing L to |x−R| saves at least
m²[L²−(x−R)²] for **every** depth history. Taking infima gives
(1) again.

## Recover the coefficient without a cap

For the direction A to B the relevant length is U+b−a. Suppose
a ≤ C_A x and x>0. The triangle inequality gives
0 ≤ U+a−b ≤ 2a. Thus

    2a (U+b−a) ≥ (U+a−b)(U+b−a) ≥ 2 m² k x R,
    U+b−a ≥ H R,                 H = m² k / C_A.                    (2)

This remains valid at k=0 by the triangle inequality, including
the case a=0 with our convention. There is no division by U+a−b.

As in [the original layered check](../two-clocks/layers-plan.md),
use its shortest direct ray with conserved horizontal slowness.
If its absolute elevation at X is at most θ, then cos(elevation)
along the ray is at least m cos θ. The horizontal projection of
its tangent has constant heading. Consequently a ≤ length of
ray ≤ x/(m cos θ). T-4535 uses C_A=1/(m cos θ) with outward
rounding. This is extra physical input to (2). A selected nonminimal
arrival with another direction need not satisfy it.

## Transfer an already published floor

The earlier [program](../two-clocks/layers.py) multiplied its
horizontal lower range by the positive part of

    K = min(1,H) − (1−m) C_B.

For 1450–1550 m/s we have m=29/31. The implemented C_B is
at least 1/m. With G=min(1,H) and G≤1, this gives

    K ≤ G − 2/29 ≤ (27/29) G ≤ (27/29) H.

For K≤0 the old term supplies zero. The new term is nonnegative
but the published old term gives no positive lower bound on it.
For positive K, multiply the old range term by **at least 29/27**.
This comparison uses the same angle intervals, horizontal baseline
and lower ranges as T-4535.

Let g be B's observed time minus A's at this receiver in ms.
Relative to fastest paths, allow A's mark to be late by up to D
ms in addition to the ±2 ms per pick. Extra delay of B works
against an A-to-B exclusion, in the sense that the measured gap is
then larger and the bound using it weaker. Subtracting the
propagation terms, the emission gap is at most
g+4+D+1000(a−b)/u. Reaching the listening point by h ms after
B's emission permits an extra 20 m plus 20 h/1000 metres of
receiver displacement. Earlier reception also obeys this necessary
condition because motion is slower than u. Thus for h≥0,

    1470 h ≥ 1000 (U+b−a) − 1450(g+4+D) − 20000.                  (3)

Positive right sides exclude hearing by the emission instant.
Only one extra D is charged. Interchange A and B and negate
g for the opposite hypothesis.

For the positive gaps in this study, a published two-way floor
F>0 at D=0 implies a winning receiver for **each** reading in
the forward direction with old range term (in metres) at least

    [1470 F + 1450(g+4) + 20000]/1000.

The receiver may differ across readings. Its gap is at least
the smaller of the two gaps, after allowing for the re-pick.
Inserting (2) and the 29/27 comparison into (3), this direction
therefore has lower bound

    F + [(2/27)(1470 F + 1450(g+4) + 20000) − 1450 D]/1470.         (4)

The residual dependence on g is increasing. In reverse, use
the *larger* positive gap with sign changed in (3) and just
U+b−a ≥ 0 in the reversed notation. The resulting bound needs
no winning direction at all. Take the smaller of the two limits.
Do not multiply a published time directly by 29/27.

## Where the argument can break

* In uniform water with u=w and all points at equal depth,
  (1) is equality at the exact angle. For R=k=1 and growing x,
  U+b−a=1+1/(sqrt(x²+1)+x) tends to 1. No universal higher
  factor in (2) holds even in this simple case.
* For two different speeds, put X and B on a fast interface,
  horizontal coordinates 0 and −300 m. A is at 400 m and 70 m
  below it in the slow layer. The least scaled time from A to
  an interface point at horizontal distance L is the minimum
  over y of sqrt(70²+y²)+m(L−y), 0≤y≤L. The first contact
  gives this lower bound and the interface run attains it.
  For L=400 and 700 the minimum is mL+70 sqrt(1−m²).
  A separate convex search in [physics.py](physics.py) checks
  both minima, (1) and (2). This example tests the metric,
  without claiming the example meets the field angle screen.
* Without horizontal invariance take X=(0,0), A=(1,0), B=(0,1)
  at equal depth. Use fast water except in a slow ball of radius
  0.1 centred at the midpoint of AX. Then U²=2m², b=m, but a>m.
  A path missing the concentric ball of radius 0.05 has length
  at least sqrt(1+4·0.05²) by crossing the midplane. A path
  reaching it has at least 0.1 length inside slow water.
  Hence both classes have a strict uniform penalty. At k=x=R=1
  equation (1) would demand more than 2m².
* Obstacles can invalidate the path transformation. One can still
  use a faster, symmetric **reference** slab when actual intersource
  travel takes at least its reference time, actual receiver
  delays relative to it are nonnegative with the initiating delay
  bounded by D, and the interval and bearing assumptions apply to
  its fastest paths. The time budget alone cannot guarantee the
  last condition. A surface return may point in another direction.
