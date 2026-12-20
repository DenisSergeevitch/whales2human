# Can two positive lags still constrain a reply?

Imagine a pulse from A, then one from B. The second arrives later at
both receivers. If the gaps differ, there is an upper limit on how far
away B could have been **if B waited for A**. An independently established
distance above it could rule out that sequence. An upper limit by itself
neither locates the animal nor establishes that a sound was heard.

This is a necessary condition derived for this analysis. Assume the
same two events on both instruments, direct propagation in a homogeneous
medium at constant isotropic speed c, and no motion faster than sound.
Reflections, bending rays, different click components, a wrong peak
or underestimated errors can invalidate its application to recordings.
The motivating timing tests are [W03](../../discoveries/paired-starts.md)
and [F01](../../theories/failed/rapid-invitation.md).

## Basic limit

Let P, Q be receivers distance D apart and let X ≤ Y be their local
times from A's arrival to B's, in seconds. A negative lag excludes
waiting under the assumptions. Equal positive lags give no finite
limit. Otherwise for 0 ≤ X < Y the distance b from B's emission to P
must satisfy

    b ≤ D² / (2c(√Y − √X)²).

For the proof use length units x = cX and y = cY. Put B's emission
at the origin, A's at vector a, and let τ be the time between emissions
multiplied by c. Waiting implies τ ≥ |a| by the triangle inequality,
including if B moved after receiving the sound. Write z = P, w = Q,
b = |z|. Let n point from A toward P, with unit length (any unit
vector if they coincide). Define f(v) = |v| − n·v ≥ 0.

The arrival identities and projection give

    x = τ + b − |z−a| = τ + n·a + f(z) ≥ f(z),
    y = τ + |w| − |w−a| ≤ τ + n·a + f(w).

Thus y−x ≤ f(w)−f(z). The square-root increment decreases with its
starting value, giving √y−√x ≤ √f(w)−√f(z). For any v,

    2b f(v) = |v−bn|² − (|v|−b)² ≤ |v−bn|²,

with equality at z. Subtraction and the reverse triangle inequality
give √(2b)(√y−√x) ≤ |w−bn|−|z−bn| ≤ D. Squaring proves the result.

## Refinement using both directions

Keep the time differences **between** receivers for A and B, each Q
minus P, multiplied by c. Call these lengths r and s. They satisfy
|r|, |s| ≤ D and h = y−x = s−r > 0. Then also

    b ≤ x/2 + [√((D²−s²)y) + √((D²−r²)x)]² / (2h²).

To see this, let e = (Q−P)/D and put U = D²−s², V = D²−r².
The range derivative along the baseline and the squared ranges give

    n·e ≤ r/D,        z·e = (sb−U/2)/D.

If z·e ≤ br/D, then b ≤ U/(2h), already covered by the displayed
limit since y ≥ h. Otherwise the largest possible n·z occurs at
n·e = r/D, with parallel transverse components. Use b−x ≤ n·z
and substitute the two expressions above to obtain

    Σρ − D²M ≤ Γ√(ρ²−D²/4),

where Σ = D²−sr, Γ = √(UV), ρ = b+s/2, M = (x+y)/2. If the left
side is positive, square and use Σ²−Γ² = D²h². The upper quadratic
root gives ρ ≤ (ΣM + Γ√(xy))/h². A nonpositive left side gives that
inequality directly. Subtract s/2 to recover the stated bound.

**Why this is only a ceiling.** For two point receivers at 0 and D,
put A at (D−r)/2, B at (D−s)/2, and set τ = (x+y)/2. This reproduces
all four arrival differences and |A−B| = h/2 ≤ τ. With nonnegative
lags and feasible across-phone differences there is always at least
this one causal geometry. Additional information is indispensable.

## From uncertain moving phones to stationary equivalents

Freeze each phone at its position on receiving B. Its measured lag L
includes at most 2ε error from two picks. If receiver speed is at most
u and c ≥ c₀, set k = u/c₀. The equivalent lag at the frozen point
lies between max(0,L−2ε)(1−k) and (L+2ε)(1+k), because the receiver
can move at most u times the elapsed time. A physical separation
at most d at a common instant gives D ≤ d/(1−k) at the two B arrival
times. Use the upper smaller lag and lower larger lag. If intervals
overlap, allow infinite range. A 1 ps numerical contact tolerance
prevents a rounded square root from creating a spurious finite answer.

The basic ceiling decreases with c. So does the refined ceiling for
fixed effective times. Write t = x/c, v = y/c, σ = s/c, α = r/c
and δ = v−t = σ−α. Twice the refined expression times δ² equals

    ctδ² + [√((D²/c−cσ²)v) + √((D²/c−cα²)t)]².

The cross term is decreasing. The derivative of the two other squared
terms is at most −2(vσ²+tα²) ≤ −tδ² since |cσ| and |cα| are at most D.
It is therefore conservative to evaluate both at c₀. Now increase D,
increase t, decrease v and decrease the absolute across-phone differences
to relax the refined bound. The function √v/(v−t) decreases for v>t.

For B subtract 2ε from the absolute across-phone time difference.
For A additionally subtract k(L_P+L_Q+4ε) to allow for both receiver
motions. Clip at zero, multiply by c₀. Keep the smaller of the two
valid upper limits per baseline. In [reach.py](reach.py) the assumed
values are c₀ = 1400 m/s, u = 10 m/s and d = nominal separation along
the array plus 1 m. Translate each limit to phone 4 by adding the same
distance allowance from P to 4 when needed. Require agreement on the
lower-lag cluster and retain the **larger** of the two limits for each
method. These are conditional sensitivity budgets, not measured errors.

Run `python -I experiments/midpoint . --checks` to verify constructed
cases. Numerical examples check the implementation. The inequalities
above do not depend on an assumed distribution of source locations.

## A one-sided test of the predicted direction

An early arrival at a distant phone can be late at B. The converse
has a physical constraint. For a given phone let a be the recorded
time from B's anchor to A's cue, and P the median of the last three
recorded B intervals. Let τ be time at B from emitting the anchor
to receiving the cue. Let P* be the median of B's actual emission
intervals. Assume the same direct wavefronts and errors as above.
Allow movement up to v = 15 m/s for B and u = 10 m/s for the phone.

Let a₀ be the true arrival gap at that phone. Travel from A straight
to the phone is at most travel via B at the instant B receives A.
The remaining distance differs from the B-anchor path by at most
v|τ| + u|a₀|. Consequently a₀ ≤ τ + (v|τ| + u|a₀|)/c.
If a₀ > 0 then τ > 0, and τ ≥ a₀(c−u)/(c+v).

For an actual B gap g and corresponding observed gap p, the same
motion bound on the two B paths gives g ≤ (p+2ε)(c+u)/(c−v).
Taking medians preserves this inequality. Thus whenever a > 2ε,

    τ/P* ≥ (a−2ε)/(P+2ε) × (c₀−u)(c₀−v)/[(c₀+v)(c₀+u)].

Take a from the phone giving the larger lower bound. P may come from
a different phone provided the same B pulses are tracked. On the
towed array require both baselines to agree on which cluster gives
the larger delay, then use the smaller of the two maxima. On two
buoys use the larger of their two values. The period comes from the
original forecast clock. A bound exceeding 0.50 contradicts an
*early* cue at B even if the primary receiver saw a < P/2.
A bound over 0.75 puts the cue past the proposed window at B.
Neither requires B to have waited or to be responding. The result
depends on correct emission and propagation assignments. It makes
no assertion about sensory processing or which sound B attended to.
