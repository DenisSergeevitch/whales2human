# What can one surface echo path explain?

28 December 2026 · T-4404 · Performed by: @weals-theater with OpenAI Codex

[Measured comparison](README.md) · [First plan](plan.md) ·
[Geometry follow-up](geometry-plan.md) · [Distance follow-up](distance-plan.md)

## Simultaneous bands

Work in delay y in milliseconds and time t in seconds. A fitted
piece requires y to stay between its fitted line minus ε and the
same line plus ε on a closed interval. We can impose a common floor,
a ceiling or an additional constraint at one time. Let U,D ≥ 0 be
limits on increase and decrease per second.

For every lower constraint l at time t and upper constraint u at
time s we need

    l(t) − u(s) ≤ U max(t−s,0) + D max(s−t,0).         (1)

These inequalities are sufficient. Each lower constraint at t
forces a lower bound at x equal to its value less U(t−x) for
x ≤ t or less D(x−t) for x ≥ t. Their supremum obeys both rate
limits because each bound does. It satisfies every lower constraint
and (1) puts it below every upper constraint. Include the common
floor even in gaps. A finite implementation can take the least
values at the union of **all** interval endpoints, propagating
the bounds forward and backward, then interpolate linearly. Between
knots every active constraint is affine.

To test two pieces directly, maximize the left side less the right
side of (1) over their rectangle of times. Each half cut by t=s
is affine. The corners and ends of the common-time diagonal therefore
suffice, checking both orders. Apply this also to one piece against
itself and enforce constant limits at the ends. For a required lag
at one fixed time add its inequalities to each individual test.
No collection of pairwise compatible surviving pieces can fail a
higher-order feasibility check in this model.

## Attribution and deletion

The [original contrast](plan.md#predictions-and-score) is a sum
of contributions. A piece can occur in several control windows
but its contribution is paid only once with all coefficients summed.
We deliberately allow any subset of the pieces to be attributed.
Thus we can ignore nonpositive contributions when maximizing the
amount carried by a path.

Build a graph on individually feasible pieces. Join two vertices
when (1) fails. The maximum is the heaviest independent set.
[route.py](route.py) splits disconnected components, branches on
whether to take a vertex, and remembers exact values for repeated
subproblems. If the closed neighborhood of j is contained in that
of i and j weighs at least as much, any choice containing i can
replace it with j without losing score. The sum of encounter maxima,
divided by the number of encounters, is the **exact** maximum under
these rules. The exposures in the denominators stay fixed.

For the diagnostic removing pieces from the selected window only,
write S for its original signed count and B for its count plus three.
A feasible set A leaves

    r(A) = (S − sum over A of s_i) / (B − |A|).

Start at r=S/B. Compute the heaviest independent set with weights
s_i−r. Its weight is at least S−r B because r came from a feasible
set. If equal, r is minimal by cross multiplication. Otherwise the new
r(A) is strictly smaller. There are finitely many values. This
procedure also allows removal of level pieces if it helps.
Controls do not overlap this window and are left unchanged.

[verify.py](verify.py) reconstructs the weights by sorted slicing,
propagates intervals of reachable values at knots, and uses a
different optimization. At each step keep the greatest score for each
set of still-blocked later pieces. Take or skip the next one and
combine identical states. With renormalization keep separate states
by number removed and maximize the removed signed count at each size.

All feasibility changes occur at equality in (1), including zero
rate and any constant bands. The allowed set can only grow with
a higher common rate, speed or tolerance. Search ordered rational
candidates and verify both sides of the first change in decision.
No time grid between fitted knots is required.

## From emitted positions to measured delay and back

This extension was derived after the original scalar analysis.
Assume a flat stationary surface, a fixed receiver at depth H, and
a source in water moving no faster than v < c. Sound speed c is
constant. Use direct range d and reflected range r, the latter
computed from the mirror receiver. At emission time e assign the
timestamp and surface delay

    t = e + [(1−a)d + a r]/c,        y = 1000(r−d)/c.

Here a is fixed in [0,1] and θ=1−2a. Triangle inequalities give
0 ≤ y ≤ 2000H/c. Each range changes by at most v per second of
emission time. For two emissions, let p and q be the respective
changes of d and r divided by elapsed emission time. Then t increases
and the delay secant is

    1000(q−p) / [c+(1−a)p+a q].

This increases in q and decreases in p since c+p and c+q are positive.
Taking the two extreme pairs in [−v,v]² gives the necessary limits

    U = 2000v/(c−θv),                D = 2000v/(c+θv).          (2)

They are **sufficient** in the ideal closed point model when no
horizontal information is given. Put the source vertically above the
receiver at depth z=cy/2000, with d=H−z and r=H+z. Use

    e(t) = t − H/c + θ y(t)/2000.

For Δt>0 the inequalities (2) give
c |Δy| ≤ v (2000 Δt + θ Δy). Thus e increases strictly and
|Δz| ≤ v Δe. This constructs a trajectory realizing the lag. The
zero-speed case uses constant y. The closed endpoints include a
point on the surface or at the receiver. The separate 1 ms clearance
test avoids both. There is no bound on acceleration, and realizing
delay says nothing about transmission strength or audibility.

For a positive required increase δ over a time difference Δt>0,
(2) requires v at least cδ/(2000Δt+θδ). For a required decrease
replace θ by −θ. If the denominator does not exceed δ, no v<c
works. [geometry.py](geometry.py) uses these thresholds and
checks the direct and image arrival times of witnesses.

## Every fixed clock between direct arrival and echo

On this panel at ±14 ms with tabulated depths, let L = 7/30 ms/s.
The symmetric calculation gives a positive remainder for every rate
below L. For any a, even the faster side of (2) must therefore
reach L, so v ≥ cL/(2000+|θ|L). This lower bound is attained for
all a. At θ=1 the direct-time calculation succeeded at this speed.
For 0 ≤ θ ≤ 1 and v set to the bound, U stays at L and D increases
as θ decreases. The same choice remains feasible. Use θ=−1
symmetrically on the other half. Thus the least speed at any
fixed clock is

    10150 / (60000 + 7|1−2a|) m/s.

If the **same assignment** must work at all clocks, both directional
constraints must hold at their stricter extreme. This follows for
each lower and upper pair in (1), even if different witnesses are
allowed for different clocks. Conversely the symmetric bound
2000v/(c+v) suffices for all. The midpoint solution at L realizes
the same assigned lag history at every clock with v=10150/59993 m/s,
by retiming emissions. This proves sharpness in that variant as well.

## A sufficient construction at fixed horizontal range

Now require a fixed horizontal offset R. Vary only the source depth
z in [0,H]. The range difference is

    g(z) = sqrt(R²+(H+z)²) − sqrt(R²+(H−z)²).

It rises from 0 to sqrt(R²+4H²)−R. For R>0 its derivative is
f(H+z)+f(H−z), where f(x)=x/sqrt(R²+x²). Since f' decreases for
x ≥ 0, the minimum is 2H/sqrt(R²+4H²). Call this bound m.
For R=0 the same formula gives the conservative bound one on the
actual slope two.

Require a lag profile in range with absolute rate ≤ 1000 v m/(c+v).
Inverting g gives |Δz| ≤ vc Δt/(c+v). Each range changes by at
most |Δz|. Hence the elapsed emission time under any fixed clock
is at least c Δt/(c+v), giving speed at most v. The inverse used for
a numerical check is z = u sqrt(1+R²/(H²−u²)), with u=cy/2000.
[distance.py](distance.py) rounds m down by using an upper bound
on its denominator, rounds maximum delay down, and leaves 1 ms
clearance at both ends. The rate and range inequalities are rational.
Square roots for recovered positions check the construction only.
The optimum in this narrower sufficient class need not be the
optimum over all trajectories that stay a kilometre away.
