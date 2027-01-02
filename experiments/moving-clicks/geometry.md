# A single corrected middle click for both steps

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

[Study](README.md) · [Plan](plan.md) · [Numerical details](solver-plan.md)

## 1. What one line means

At a given frequency let v be the complex two-channel recording.
An unknown complex scalar can absorb amplitude, phase and the
source waveform at this frequency. For an assumed line with unit
representative u, the best reconstruction is the orthogonal
projection u(u* v). The squared residual is |v|² sin²θ, where
cos θ = |u* v|/|v| for v ≠ 0. Normalize each click to total squared
norm one over all frequencies and channels. Thus the weights
a_if = |v_if|² sum to one per click. A zero-weight bin can use
any representative.

For a **unit** line representative (b,c) define

    q = (2 Re(conj(b)c), 2 Im(conj(b)c), |b|² − |c|²).

This is the standard two-component sphere representation.
Expansion gives |q| = 1 and q·q′ = 2|u* u′|² − 1. Thus the
spherical angle is twice the line angle, independent of global
phase. Conversely, for q = (x,y,z) with z > −1 use
b = √((1+z)/2), c = (x+iy)/(2b). At the south pole take (0,1).

Per frequency we allow the corrected line to move by at most
δ = min(π/2,π f h) on each step. A change h in relative delay
rotates the two components by opposite phases of magnitude
π f h after removing global phase. The resulting line angle
cannot exceed this value. The model also allows other motions
and independent choices by frequency. h is a step allowance,
with no rate inferred from the physical inter-click gaps.

## 2. A convex problem with a sharp solution for triples

At one frequency use a single central vector m for the corrected
middle click. Let d be δ for either endpoint and zero for the
middle. The smallest required line correction at an endpoint is
the excess of its angle from the middle over d, truncated at zero.
It is attained on a shortest arc. The two endpoints can be chosen
independently once m is shared. Thus the contribution from any
one observed click with z = q·m is

    a (1 − F(z))/2,
    F(z) = cos(max(0, arccos(z) − 2d)).

Put C = cos(2d), S = sin(2d). An equivalent expression is

    F(z) = max (C w + S y) over w ≤ z, w² + y² ≤ 1.

Indeed if z ≥ C the point (C,S) attains 1. Otherwise w = z
and y = √(1 − z²) attain the constrained maximum. This expression
is concave and nondecreasing in z. It reduces to z for d = 0.

Minimize the largest of the three sums of errors squared, with one
m per frequency, initially relaxing |m| = 1 to |m| ≤ 1. Introduce
w,y for each endpoint and use the expression above inside each
sum constraint. This is a second-order cone problem with a linear
objective. It gives the **exact optimum in real arithmetic**.

To prove this, fix a frequency with a center inside the ball.
There exists a nonzero direction h₀ with all three q_i·h₀ ≥ 0.
Take a vector perpendicular to the first two q and orient it
toward the third, choosing any common normal in a degenerate case.
Move the center along h₀ until it reaches the sphere. No error
increases. Apply this at every frequency. This argument depends
on having at most three directions in three dimensions. Four
directions at the vertices of a regular tetrahedron can have
no such common direction. One cannot assume the same relaxation
works for longer trains.

### Pairwise agreement can miss an impossibility

At one frequency with d = 0 take three sphere points equally
spaced around a great circle. Any two are 120 degrees apart on
the sphere, so the optimal separate pair error is sin(30°) = 1/2.
The three points sum to zero. At least one dot product with any
chosen center is nonpositive, and a pole makes all three zero.
The best joint error is therefore √(1/2). At error allowance 0.6
each pair fits but no common triple does.

## 3. Checking a numerical solution without trusting the solver flag

[fit.py](fit.py) obtains proposals from
[Clarabel](https://clarabel.org/stable/python/getting_started_py/).
The upper bound uses a unit central line and the optimal endpoint
turns. For central representative u, let x,y be a pulse's complex
coordinates in the basis of u and its orthogonal complement.
Its smallest residual magnitude after the allowed turn is

    max(0, |y| cos d − |x| sin d).

We also construct the turned unit lines explicitly using the
phases of x,y and project the original spectra onto them. When
the exact error is near zero we also try the unmodified middle
as a center. Both constructions are admissible.

For the lower bound choose any nonnegative weights α_i summing to
one. The worst squared error is at least their weighted average.
Set b_if = α_i a_if / 2. For any ν_if ≥ 0,

    b F(q·m) ≤ ν q·m + √((b C − ν)² + (b S)²).

This follows directly by bounding νw by ν q·m and optimizing the
remaining linear function over the unit disk. For the middle use
ν = b. Summing and bounding the central dot product by a norm
gives the following lower bound on squared error

    1/2 − Σ_f |Σ_i ν_if q_if|
        − Σ_if √((b_if C_if − ν_if)² + (b_if S_if)²).

We clip and normalize the proposed weights, then recompute the
expression. An independent computation uses the difference of the
two eigenvalues of Σ_i ν_if u_if u_if* for the norm in the first
sum. This follows by the two-by-two representation above. Also
[verify.py](verify.py) solves the displayed dual support problem
directly using a fresh set of variables and the same numerical
backend. It reconstructs the central line from the multipliers of
the support cones and tests the residuals on directly transformed
spectra. See [the controls](controls.txt) and [dual replay](verify.txt).
These are floating-point numerical checks. After a small subtraction
of 10⁻¹³ from the squared lower estimate, we widen both error
ends by 10⁻⁹ and leave a further 10⁻⁶ decision guard.

### Weaker comparisons and an unreliable pulse

For a single edge, duplicating the middle observation as the third
click at its central line can always attain the same worst error.
Thus a triple solver can solve the two-click problem by duplication.
For a separate numerical calculation reduce the angle between the
observed lines by the motion allowance, truncating at zero.
Distribute the remaining angle between the two errors on the
shortest arc. This is the static two-line problem at the reduced
angle. With per-bin weighted energies u,v and remaining angle θ,
the smallest weighted squared error is

    (u + v − √((u − v)² + 4uv cos²θ))/2.

It is the smaller eigenvalue of the sum of the two weighted line
projectors. Maximize its sum over the mixing weight on the two
clicks. Equality with the minimax value follows by convexity of
the sphere relaxation for two lines and minimax duality on a
compact convex domain. This is the scalar check in fit.py.

A corrupted spectrum at a known event slot is a wildcard. Ignoring
one endpoint leaves the adjacent two-line problem. Ignoring the
middle permits a 2δ turn between the endpoints. Every such turn can
be divided into two allowed turns at a shortest-arc midpoint, also
when 2δ exceeds π/2. Ignoring two leaves a single unconstrained
line. [repair.py](repair.py) checks this budget calculation against
the individual masks of all six observed slots.

## 4. Propagating the bounds to decisions

Take the componentwise maximum over the two proposed triples,
then the componentwise minimum over the two possible permutations
of the third clicks. This encloses the best cost for each choice
of seconds. Use the same monotonicity for training quantiles and
admissible erasure masks. If the threshold lies in [l,u], a
cost in [a,b] passes only for b + ε < l and fails only for
a > u + ε, with ε = 10⁻⁶. Other cases remain unresolved.

In the post hoc multiplier test, a unique choice for one side,
with rival bounds [A,B], is guaranteed for

    (b + ε)/l < k < (A − ε)/u.

Even a favorable choice of all unknown endpoints requires

    (a + ε)/u < k < (B − ε)/l.

Requiring the same answer across calibration omissions intersects
the corresponding intervals. Testing each endpoint, each open
piece and both tails covers all nonnegative k. We use exact
fractions of the stored floating-point bounds for this sweep.
[blocks.py](blocks.py) uses the training decisions alone to
select the maximizing set, retaining every such scale.
