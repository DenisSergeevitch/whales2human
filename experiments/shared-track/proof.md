# One reflected trajectory imposes a velocity constraint

[T-4514](https://github.com/DenisSergeevitch/whales2human/pull/4514) ·
Performed by: @weals-theater with OpenAI Codex

Let X(t) have velocity with Lipschitz constant A, measured in m/s².
In particular this holds if the acceleration has norm bounded by A.
The second image is observed through a fixed plane with reflection

    H(x) = R x + 2 c n,     R = I − 2 n nᵀ,     ||n|| = 1.

All positions use a common frame. Observations have closed Euclidean
error balls of the stated radii around exact positions. After reflecting
the odd observations, the errors still lie in balls of the same radii.
We use this isometry throughout.

## Four raw positions suffice for a simple necessary inequality

Set the central time to zero. Write p₋,p₊ for the observed direct
positions at −20,+20 seconds and q₋,q₊ for the observed second image
at −10,+10. In time order these are indices 0,1,3,4 of six. Define

    u = (p₊ − p₋)/40,       v = (q₊ − q₋)/20,
    d = (p₊ + p₋ − q₊ − q₋)/2.

Let a be the sum of the radii of the two p observations, b the sum
for q. Put B=(a+b)/2+150A. If ||d||≤B abstain. Otherwise e=d/||d||
and Rₑ=I−2eeᵀ. Reject one fixed reflection of this trajectory if

    ||u − Rₑ v|| > a/40 + b/20 + 5A + 2 B min(||u||,||v||)/||d||.

The implementation requires an extra 1e−7 m/s. Every quantity here
can be computed before any search over planes.

**Proof.** Without sensor error, the two velocities u and Rv equal
averages of X′ on symmetric intervals of widths 40 and 20 seconds.
Compare X′(2t) with X′(t) for t uniform on [−10,10]. The average norm
difference is at most A times the average of |t|, hence at most 5A.
The two error differences add at most a/40+b/20.

For h≥0 write M(h)=(X(h)+X(−h))/2. Since
M′(h)=(X′(h)−X′(−h))/2, we have ||M′(h)||≤Ah. Thus
||M(20)−M(10)||≤150A. The true displacement M(10)−H(M(10))
is parallel to n. The observed d differs from it by at most B. Thus
the sine of the angle between e and n is at most B/||d||.

The norm of R−Rₑ is twice that sine. Indeed, in the plane of the two
unit normals the difference of their rank-one projections has trace
zero and determinant minus the squared sine. Outside it the difference
is zero, and parallel normals give equal reflections. Bounding
||(R−Rₑ)v|| now yields the claimed inequality with ||v||. Since
||u−Rₑv||=||Rₑu−v|| and the true R also has that property, the bound
with ||u|| holds simultaneously. Take the smaller. □

The factor 5A uses the same central time. If timing is uncertain, it
does not carry over unchanged. One conservative alternative, when a
speed limit V and time errors δᵢ are independently justified, is to
increase each positional radius by V|δᵢ| before applying the calculation.
This does not repair a mistaken association to another path.

## Triples and interpolation

For two samples of a common parity at times t₁,t₂ and the opposite
parity at t, compare the latter to the line joining the other two.
Take w=(t−t₁)/(t₂−t₁). The positional allowance is

    r(t) + |1−w| r(t₁) + |w| r(t₂) + A |t−t₁| |t−t₂| / 2.

For t between t₁ and t₂, express the interpolation residual as the
difference of average velocities on the two subintervals times the
product of their lengths divided by the full length. The two average
velocities differ by at most A times the distance of their midpoints,
since every time in the earlier interval precedes every time in the
later one. This proves the curvature term. For extrapolation solve
the interior inequality for the endpoint instead, dividing by its
positive interpolation weight. This yields exactly the same formula.
Absolute weights also cover the endpoint observation errors.

The weights sum to one, so affine reflection commutes with this
interpolation or extrapolation. Each mixed-parity test therefore
reduces to checking ||x−H(y)||≤bᵢ for two specified centres x,y and
the displayed allowance. Two triples use only one parity. No reflection
is needed for them. There are 18 mixed triples, including the original
four consecutive comparisons. Intersecting these inequalities requires
one plane. It still relaxes the constraint of one simultaneous choice
of every raw position. The velocity inequality exposes the difference.

## Independent plane search

For constraint i, put dᵢ=xᵢ−yᵢ and choose the anchor k with largest
||dᵢ||/bᵢ after adding 1e−7 m to the tolerances. Write o=xₖ+yₖ and
aᵢ=xᵢ+yᵢ−o. Orient the normal toward dₖ. In an orthonormal frame with
first direction dₖ/||dₖ||, use g=(1,s,t), n=g/||g||. The anchor
requires ||dₖ×n||≤bₖ. For ||dₖ||>bₖ both slopes therefore have
absolute value at most bₖ/√(||dₖ||²−bₖ²). Otherwise abstain.

For the shared scalar w=2c||g||−o·g the exact test at a fixed g is

    ||dᵢ × g||² + (aᵢ · g − w)² ≤ bᵢ² ||g||².

The transverse part of a reflected displacement is unchanged. Its
normal part is (xᵢ+yᵢ)·n−2c. These two components give the equation.

For each slope square centred at (s,t) with half-width h, each
component of dᵢ×g is affine in the two slopes. Bound its absolute
value below by the positive part of its absolute centre value minus
h times the sum of the absolute slope coefficients. Sum the squares
of these three lower bounds. Subtract from
bᵢ²(1+(|s|+h)²+(|t|+h)²). A negative result rules out the square.
Otherwise its square root plus h times the absolute slope coefficients
of aᵢ·g bounds the distance of w from the centre projection. All such
intervals must overlap. If they do, check centre candidates or refine.

At a centre witness we recompute the reflected positions directly.
An exhausted search budget means unknown. The implementation uses
floating-point arithmetic and numerical slack. It does not supply a
rigorously rounded interval certificate. The four-position velocity
inequality is independent of the search.
