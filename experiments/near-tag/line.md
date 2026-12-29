# Three peripheral receivers can recover distance without knowing speed

The [circle calculation](circle.md) left an ambiguity even with
perfect clocks for one interval of possible speeds. This
[exploratory extension](line-plan.md) changes the geometry.
Use four collinear receivers at 0, −L, +L and +2L with the
reference at zero. Allow the source anywhere in three dimensions.
Only one matched direct pulse is required. Its emission epoch
is unknown and one constant positive speed c is used at all
receivers in each possible explanation.

## What three lags determine

Let r be the distance to the reference, x the source's signed
projection on the line and p,q,z the three arrival lags in the
order −L,+L,+2L. At a receiver with signed coordinate t and lag d,

    r+c d = √(r²+t²−2xt)
    c²d²+2cr d+2xt = t².

The three second equations are linear in c², 2cr and x. Add the
first two. Also subtract twice the +L equation from the +2L
equation. Both right sides are 2L². Equating the left sides gives

    D = p+3q−z,   F = z²−p²−3q²,    c² F = 2cr D.

If D≠0 the data force

    W = F/D = 2r/c
    c = L √(2/(p²+q²+(p+q)W)),   r = cW/2
    x = (L²−c²q²−2crq)/(2L).

Check W≥0, a positive denominator, |x|≤r and all original square
root equations. A solution introduced by squaring need not be
physical. The azimuth of the perpendicular component remains free.
The [code](line.py) includes the direct checks.

For **every source at r<L/2** the triangle inequality gives

    c(p+q) ≥ 2L−2r,   cq ≥ L−2r,   c(z−q) ≤ L,
    cD = c(p+q)+cq−c(z−q) ≥ 2L−4r > 0.

These are statements about the true source only. The competing
explanation need not be close. It would have the same D and hence
the same distance. At the reference itself the three lags are
L/c,L/c,2L/c, giving W=0.

**The strict radius matters.** At x=L/2 the +L lag is zero.
Both other lags equal (√(r²+2L²)−r)/c. The entire plane x=L/2
can share all three lags if c is free to change. In particular
a source at distance L/2 and arbitrarily distant sources can
produce the same observations. The chosen speeds may be physically
implausible. The result here assumes no speed bounds.

To see all singular cases for exact consistent inputs, D=0
forces F=0. Substituting z=p+3q gives 6q(p+q)=0.

- If q=0, x=L/2 as above. If p=0, x=−L/2, and if z=0, x=L.
  Neither of these latter planes alone is singular.
- If p+q=0, equality in the triangle inequality for the vectors
  from the two sites ±L to the source puts it on the line with
  |x|≥L. On x≤−L the lag triple is (−L,L,2L)/c. On x≥2L it
  is (L,−L,−2L)/c. Both are singular, including the two outer
  receivers. On L≤x<2L the final lag is 2(L−x)/c, so D≠0 even
  at +L.

## Why two peripheral receivers cannot do this at arbitrary positive speed

Take a near source at the reference and a far alternative at range
r. Let the two sites have lengths d,e in unit directions u,v.
The near lags are d/c and e/c. If both lie on one ray, put the
far source on its opposite ray and keep speed c. The same argument
handles a repeated site or a site at the origin.

Otherwise choose 0<λ<1 satisfying 4rλ=(d+e)(1−λ²) and use speed
λc in the far explanation. Required distances to the two sites
are r+λd and r+λe. Squaring shows that the far point y must obey

    uᵀy = (d−e)(1−λ²)/4 = K,   vᵀy = −K.

Take y₀=2K(u−v)/||u−v||². This realizes both projections,
including for opposite directions. Its length stays bounded as
r grows for these fixed sites. In three dimensions one can add
a component perpendicular to both directions to reach any
sufficiently large r. Shift the emission time to align the
reference arrivals. The same complete record now has a near and
a far explanation. This is a minimum channel count for a guarantee
with **completely unknown positive speed**. It does not impose that
count on a model with a bounded speed interval.

## A noisy test for a far alternative

Allow ±ε timestamp error on every reading, including the reference.
With observed lags put

    p_l=p_obs−2ε,   q_l=q_obs−2ε,   z_h=z_obs+2ε,
    D_l=p_l+3q_l−z_h,   U=(z_h²−p_l²−3q_l²)/D_l,
    P=(p_l+q_l)/2.

Require positive p_l, q_l, z_obs−2ε and D_l and nonnegative U.
Then W≤U in any consistent world. Since p²+q²≥2((p+q)/2)², the
range formula gives

    r ≤ L U / (2√(P(P+U))).

The right side increases in U≥0 and decreases in P>0. A bound
strictly below b excludes all far alternatives. A different
observation may require abstention. No conclusion that a source
is inside a follows without a promise that sources between a and
b are excluded.

## A uniform test before any data

Let true near sources have speed at most w. No upper or lower
speed bound is needed in the far alternative here. Normalize all
lags by multiplying by the near world's c/L. Write f=a/L and
η=4wε/L. Each endpoint above is within η of its true normalized
lag. From now to the final display all lag symbols are normalized.

Assume 1−2f>η, so the positive-lag checks hold, and K=2−4f−5η>0.
The earlier inequalities give D_l≥K and P≥S=1−f−η. Also
0≤D−D_l≤5η. The numerator of U exceeds F by at most
2(z+p+3q)η+η² ≤12η+η², since z≤2 and p,q≤1. For the near
world F/D=2r/L≤2f. Therefore

    U ≤ W_max = 2f + ((12+10f)η+η²)/K.

The expression for r is unchanged by a common rescaling of its
lag inputs. Thus every near source passes the exclusion test if

    L W_max / (2√(S(S+W_max))) < b.

For L=100 m, a=15 m, b=30 m, w=1600 m/s and ε=0.5 ms, the
square of the bound is exactly 1265749298000/1441716411 m²,
below 900 m². This gives 29.63016 m rounded up. It is a
sufficient bound. With 1 ms the calculation no longer certifies
separation. Even at 0.5 ms adding 0.25 m position error per
receiver loses this particular guarantee when both speeds are
at least 1400 m/s and the classes refer to the nominal origin.
We did not construct a collision for either failed bound.

The [numerical checks](line_check.py) evaluate the squared system
independently, compare signed lag formulas and exercise zero lags,
both axial rays, repeated sites and near-boundary cases. At
49.999 m in the 100 m example the largest range discrepancy
across the two calculations is below 7×10⁻¹⁰ m in the synthetic
test. The algebra becomes singular on the plane at 50 m. The
[sweep](line_check.txt) covers 90,027 positions including repeated
origins and 17 timing perturbations each, with no error on this
grid. These are checks of the calculation, with no field rate
or empirical noise calibration.
