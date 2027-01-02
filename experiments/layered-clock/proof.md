# A time bound for a possible acoustic response in horizontal layers

[Question and fixed screen](plan.md) · [Integer implementation](layer.py) · [Rational audit](audit.py)

## Clock, units and physical assumptions

Let X and Y denote emission points. Write T(A,B) for **w times** minimum travel time, a length. Use a static medium with isotropic speed c depending only on depth, u ≤ c ≤ w. Write k=(u/w)². Each admissible depth lies in a horizontal layer. Travel along verticals and all horizontal changes of path below must be possible. There is no boundary in the horizontal directions. In particular this argument does not cover intervening land, a bottom that cuts off the modified path, horizontal gradients, currents or a selected nonminimal ray. A constant profile is allowed. A vertically turning fastest path is also allowed.

Suppose information starts with X's emission and must arrive at Y by the other emission. If it is heard before that emission at a point that can move to Y no faster than u, travel from there to Y is covered by the intervening time. For a nominal recorder P let a=T(X,P), b=T(Y,P), c₀=T(X,Y) and S=c₀+b. The triangle inequality and that hypothesis give

    b ≤ S,     a ≤ S ≤ a+d,

where d bounds the later minus earlier arrival at P in length units. At the primary threshold even zero processing time is allowed. The limit pertains to information **from this particular pulse**. A receiver offset e permits an extra we/u. Allowing reception up to h after emission at a listener moving at most v ≤ u adds at most wh+(w/u)vh as well. For earlier reception, v ≤ u absorbs the time-dependent term. The 250 ms sensitivity grants an additional time budget at the same proposed source, without evidence of an earlier cue there.

## Horizontal time and differences between buoys

Use a parameter t in [0,1] and normalize the speed to s(z)=c(z)/w. On an absolutely continuous path of horizontal position H(t) and depth z(t), length is the integral of the Euclidean velocity norm divided by s. The infimum of the energy

    ∫ ( |H′|² + |z′|² ) / s(z)² dt

is the square of T. This follows from Cauchy–Schwarz and reparametrization at constant acoustic speed. It also follows by restricting to rectifiable paths of positive length and taking an infimum. The zero-length case is immediate.

For fixed z(t) and horizontal displacement x, the minimum horizontal energy is |x|²/I where I=∫s(z)²dt. Weighted Cauchy–Schwarz gives the lower bound. The choice H′=x s(z)²/I attains it. With k ≤ I ≤ 1, the square of T for fixed endpoint depths is the infimum over z of affine functions of squared horizontal distance with slopes between 1 and 1/k. Its secant slopes satisfy the same bounds. Indeed, for a positive increment every candidate increases by at least the increment and at most the increment divided by k. Take infima on both sides. This step needs neither a fitted speed profile nor differentiability of a ray.

Take horizontal vectors x=X−P and g between P and a second recorder moved vertically to P's depth. If the time to the moved second recorder is a+δ, then for some λ in [k,1]

    |g|² − 2g·x = λ[(a+δ)² − a²].

When the squared-distance change is zero both sides vanish. For a>0 this gives the projection formula in the plan. Since T dominates horizontal distance, |g| ≤ 2a+δ. Thus R in the plan bounds 2a below. The triangle inequality and the direct vertical path justify the depth allowance. Perturbations in three-dimensional receiver position cost at most w/u times their norm. We use the larger allowance for the two marks at each recorder.

For q=1/a the factor δ(1+δq/2) is nondecreasing on δ≥−1/q. For the lower bound on the projection use the largest allowed δ and the endpoint of [k,1] maximizing the signed product. Its value at fixed δ is affine in q. For the upper bound use the smallest allowed δ only when it is in that domain throughout the bin. Otherwise use |g|. Because |x|≤a, clipping and signed sums of intervals preserve all possible projections.

## The cost of going through Y

Now let y be the horizontal vector Y−P. Assume a,b positive. Traverse the route P to Y to X using fastest paths in scaled travel times b and c₀. On [0,S] its energy equals S. Define B and C as integrals of s² on the two legs, K=B+C. Thus kb ≤ B ≤ b and kc₀ ≤ C ≤ c₀. Keep this depth history but redistribute horizontal velocity over the full interval. The minimum horizontal energy of that single segment is |x|²/K. With the waypoint the actual horizontal energy is at least |y|²/B + |x−y|²/C. The modified path is feasible and its energy is at least a²/S. Subtraction gives

    S² − a² ≥ S ( |y|²/B + |x−y|²/C − |x|²/K )
            = S K/(B C) |y − (B/K) x|².

For c₀>0 put m=B a/(K b) and L=|y/b − m x/a|². The right side gives the energy premise used in the algebra check,

    S b² K L ≤ (S²−a²) B C.

When c₀=0, X=Y, m=1 and L=0. If the infimum is unattained, apply the argument to paths approaching both minima. Their scaled durations converge to b and c₀. B and C have convergent subsequences, and the multiplied inequality passes to the limit. The definition of m is continuous here since b>0 and K≥kb.

Because S B C ≤ b(S−b)K (expand the difference as bB(c₀−C)+c₀C(b−B)) and S²−a² ≤ 2Sd,

    b S L ≤ 2d (S−b),      L ≤ 2d (1/b − 1/S).

For 1/a in [l,r] and 1/b in [s,t], the interval conditions are

    k/(1+d r) ≤ k a/S ≤ m ≤ 1/k,
    l/(1+d l) ≤ 1/(a+d) ≤ 1/S ≤ 1/b ≤ t.

In particular L ≤ 2d [t−l/(1+d l)]. Each projection along a vector g has squared discrepancy at most |g|² L. Comparing this upper bound with the squared gap between the two projection intervals proves each rejection used by the program. The multiplier can vary across tests in this relaxation. This enlarges the permitted set and cannot invalidate an exclusion. No upper bound on source range is used.

## What the stress tests cover

With first arrivals and arbitrary row identity, a response must have nonnegative order at every nominal receiver, by the triangle inequality. If the two mark intervals cannot overlap, the earlier local one must be the putative cue. In the surface stress, assume a direct arrival and at most one surface return per pulse with the capped excess in the plan. For a fastest path constrained to visit the surface this cap follows by following the direct path to the receiver, then going vertically up and back. The cost is at most twice depth divided by u in seconds. Moving the end point of either minimum costs at most the position allowance times w/u. An arbitrary specular return need not satisfy this shortest-via-surface condition. We use the cap as an assumption. A gap exceeding the cap plus errors cannot be two such copies of one emission, nor can the later mark be the cue under that model. The programs discard ambiguous receivers and treat inconsistent sorted assignments as unresolved.

No bound on measured speed, a real path, source identification or the reliability of a candidate sound is proved by the algebra. Neither an unresolved interval nor a feasible configuration establishes a reply.

## A separate spatial check on the input links

The time screen itself does not require a direction estimate, a plane wave at a buoy or a compass. The later [angular diagnostic](direction-plan.md) adds assumptions deliberately. An equilateral array has hydrophone spacing h=0.385 m. The three edges from the top sensor have Gram matrix h²(I+11ᵀ)/2 and inverse 2(I−11ᵀ/4)/h². For a locally plane wave and signed top-to-side delays p in samples, multiply by the assumed speed divided by sampling frequency. The delay vector is the projection on the edges up to an overall sign. Thus the squared norm of the reconstructed vector is

    N(p)² = (14691/385000)² (4∑pᵢ²−(∑pᵢ)²)/2.

Replacing p by p−q gives the squared distance of two estimates in the same instrument frame. Any common orthogonal transformation drops out. We allow additional change of direction from rotation between the two arrivals. We have not measured that rotation. An individual lag error ≤2 samples contributes at most 2√6 × 14691/385000 < 0.187 per reconstructed vector. For 3 samples use 0.281. Neither limit is a confidence interval.

For true unit vectors n and m, let D=|n−m|. A lower bound on a difference projection bounds D below. A lower bound on a sum projection bounds D above by |n+m|²=4−D². For the direct test we use the nominal ranges and the direct projection enclosures of T-4242. If a true receiving point is within e of a nominal position of range R, the change of unit direction is at most 2e/R. This follows by first keeping the nominal denominator and then changing it to the true one. Include both terms using the bin maxima of 1/R. A contradiction must hold in all allowed range bins at a usable receiver. Failure to find one means only that this necessary check did not rule out the link.

In the layer test we instead use a pivot at the actual position P* of each received pulse. To evaluate g, translate the nominal horizontal baseline to P*. Moving the other receiver to this new point changes its position by at most the sum of both position allowances plus the nominal depth difference. This is exactly the budget already used to bound δ. No limit on the derivative of the ray angle with receiver position is needed. On a regular minimizing ray parametrized in scaled time the horizontal component of velocity is s² x/I, with I the integral of s² on the path. The horizontal unit tangent at the receiver is therefore s(P*)x/I. Since ka ≤ I ≤ a, this multiplies x/a by a factor in [u/w,1/k]. We bound sum and difference projections **horizontally**, still using the full three-dimensional unit-vector identity. Using 1469.1 m/s in the direction reconstruction instead of the local speed can change a unit vector by at most 0.021 for speeds between 1450 and 1500 m/s. Each lag alternative in the plan is included by expanding the possible chord interval. The measured inter-sensor spacing, local plane approximation, lag errors, regular endpoint, array rotation limits and the two-source link itself are conditional. The argument cannot decide which failed.

## Scope of the mechanical check

[ByLayer.lean](ByLayer.lean) proves seven ordered-field statements or field identities using only Std. [CheckByLayer.lean](CheckByLayer.lean) applies them to independently written signatures. The statements include the scalar energy identity, multiplier limits, inverse-time bound, capacity comparison, passage from the energy inequality to the time budget, and final interval condition. [lean_check.py](lean_check.py) replays the two modules and rejects the opposite inequality. It does not formalize integration, the existence of sound paths, membership of observations in the model, clocks, the detector or the complete program.

As a separate numerical challenge, [test_gradient.py](test_gradient.py) uses a linear speed gradient γ in a layer, with the constant-gradient circular ray travel time

    2 asinh(γ |X−P|/(2 √(c(X)c(P)))) / γ.

The scaled metric is that of the upper half-space with coordinate c/|γ|. This expression follows from the hyperbolic distance formula, or integrating around the orthogonal circle. The tangent is obtained by differentiating the time with respect to the endpoint. The test uses gradients of both signs. For these constructed examples depths are between 45 and 125 m and horizontal spans at most 800√2 m. A circle turning between endpoints can extend by at most |γ| times the squared horizontal span divided by 8 times the minimum endpoint speed (bound the turn using the endpoint nearer the apex horizontally). This is less than 17 m. Thus the circular rays stay inside the layer where the speeds are within the test limits. A monotone arc stays between endpoint depths. Limit the permitted depth domain to that layer. This verifies the control geometry, not a fjord profile.
