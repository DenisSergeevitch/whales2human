# What would another receiver measure?

There is **no vertical test recording at this event**. These are prospective measurements for the [six-channel ambiguity](six.md). They reuse the seven numerical examples, including the nominal depth errors on the original line. A new measurement needs its own independent calibration.

[One sensor](vertical-plan.md) targets the exact line-equivalent family. [Three sensors](string-plan.md) test a much wider direct-source family. The original [interval test](stackcheck.py) certifies 75 m but cannot certify 60 m. The refinement below was derived **after** those results.

Run [`python -IB stringproof.py`](stringproof.py) with [six-fit.tsv](six-fit.tsv) beside it. The script uses rational arithmetic with square roots enclosed to 10⁻²² m. Its output includes outward bounds and 280 direct controls. These are predictions conditional on seven fitted models, one identified pressure component per path, and the respective clock and pose budgets. Matching pressure peaks to the same emission and path remains a separate empirical problem.

## Reading the comparison

The first calculation bounds two differences from the top station separately.
Each difference may use the full error at the top. The sharper check
requires **one common set of three arrival times** and keeps both
differences consistent with that same top stamp and sound speed.

| Total span b | Original test, models excluded out of seven | Lower bound on the refined margin D−L at H=6 m |
| ---: | ---: | ---: |
| 30 m | 0 | −0.5501 m |
| 40 m | 0 | −0.2541 m |
| 50 m | 0 | −0.0587 m |
| 60 m | 0 | +0.0781 m |
| 75 m | 7 | +0.2246 m |
| 90 m | 7 | +0.3280 m |
| 120 m | 7 | +0.4643 m |

These are seven parameter sets from one recording. Each positive margin
excludes a single direct rival for **all seven** sets in this model.
A nonpositive lower bound alone is inconclusive. The explicit 50 m
counterexample below uses the first row's own top depth. The original
test excluded none of 5,292 synthetic direct controls. The sharper
test also kept all 280 nominal direct controls.

## Seventh receiver

For a candidate that agrees exactly with one off-axis image arrival at each position, three distinct arrival positions on the tow line force the same emission time at fixed sound speed. A difference of squared source ranges is affine in the along-line coordinate. With unequal emission times it would also be a nonconstant affine function of arrival time. That would put three points of the off-axis source's strictly convex arrival graph on one line. Distinct sensors cannot meet at the same arrival position because the wavefront reaches that position at a unique time and the array has nonzero spacings. Equal emissions then force equal line projection and squared range at the origin.

All seven rows have a real positive transverse coordinate for the surface rival. Write Z for the depth of P. At a *stationary* station displaced down by d from the point a=15 m at reference time, a rival at depth zQ has squared range equal to the image squared range minus 2d(Z+zQ). Upper-bound the rival by taking zQ=0. Subtract the same early arrival to form a delay within this station. Deeper rivals arrive earlier. Keeping P fixed within each row, allowing independent 0.10 m displacements at both arrivals, ±20 ppm on elapsed travel time and ±100 µs per peak, the pooled 15 m margin is **237.0224–237.0225 µs**. At 10 m the pooled bounds overlap by 88.08 µs even though each row separately separates by at least 3.1547 µs. At 5 m even the paired test fails. This comparison only covers exact line-equivalents.

## Three synchronized receivers

The middle station is at the point a=15 m along the original line at reference time. The nominal top is 20 m vertically above this point. Below, a denotes the **vertical** top-to-middle spacing. Depth is positive down. Take the **late branch alone**, freeze the stations, and allow a new direct source anywhere underwater or on the surface, even if it would fail to match the cable. The three stamps must all refer to one wavefront. No pairing by the loudest peak, no reflection from the direct rival and no hypothesized behavior are needed for this particular comparison. A second ray or mixed components break the premise.

Let A,B be nominal image delays from the upper sensor to the middle and bottom, a=20 m and b the total length. Let H equal the actual nominal top depth z, or a conservative upper bound on z. For rival speed c define

    N = cB,    r = (b² + 2bH − N²)/(2N),
    M = sqrt(r² + a² + 2aH) − r,    D = cA − M.

Here 0<N<b. At H=z, r is the top range of a surface rival matching the bottom delay exactly. For D≥0 the **smallest possible diameter** of the three nominal residuals in rival metres is D.

To see this, write m,n for any rival's two distance differences from the top and u for its top range. For n≤0 convexity gives m≤an/b≤0. For 0<n≤b, nonnegative depth implies u≤r(n), substituting n for N. At fixed n,

    m = sqrt((u+an/b)² − a(b−a)(1−n²/b²)) − u

is nondecreasing in u. Thus m≤M(n). Both M(n) and n−M(n) increase with n, since the surface ranges at all three sensors shrink as horizontal distance to a source at the surface falls and the shallower range shrinks faster. If n≤N then m≤M(N). If n≥N then n−m≥N−M(N). Either way two residuals among 0, m−cA, n−N differ by at least D. The surface rival achieves 0,−D,0. H>z relaxes this to a lower bound.

The diameter here means the largest residual minus the smallest. An arbitrary emission time centers the residuals. Independent adversarial position and timestamp errors in **both** hypotheses allow a diameter of

    L = 2e(1+c/ci) + 4ct,

where ci is image speed, e is Euclidean position error per sensor and t includes synchronization error per stamp. D>L excludes a direct source. At H=z and 0≤D≤L a common observation exists. Center the three residuals at ±D/2 and split each correction between the two models in proportion to their available radii c(e/ci+t) and e+ct. Radial shifts up to e realize the range corrections because all relevant ranges exceed e. This construction presumes independent pose uncertainty in each explanation.

Only c=1450 and 1550 need checking. Write Ra=r+M and Rb=r+N. Then dM/dN=(M/N)(Rb/Ra). The ratio M/N is a positive constant times (Rb+r)/(Ra+r), whose log derivative in r is 1/Rb−1/Ra<0. Rb/Ra also decreases with r. Since r decreases with N, M is convex in N, and D−L is concave in c. The minimum occurs at an endpoint.

The interval of rival speeds is [1450,1550] m/s. At e=0.10 m and t=100 µs, **60 m** is the first passing length on the planned grid. At 75 m, the H=6 m slack exceeds 0.2246098 m. Holding the other budget fixed, the critical t lies in [138.7258387,138.7258388] µs and the critical e in [0.1571042,0.1571043] m. With exact row depths these limits become [145.4892459,145.4892460] µs and [0.1670773,0.1670774] m. Strictly below the limit is required. At 50 m even the exact first row admits a surface rival at 1450 m/s with top range 191.6462371–191.6462372 m and D<0.951170 m against L>0.973333 m.

### Continuous length check

For 20≤b≤120, let R be the image top range, h=z+Z its vertical separation, q=ci B/b and λ=c/ci. Then

    2Rq + bq² = b + 2h,     q′ = (1−q²)/(2(R+bq)),
    λr = R + (H−h)/q + b(1−λ²)q/2.

The row bounds give 490<R<5010, h>55, 0<q≤(120+2h)/(2R)<1/4 and λ<1.05. Thus 2(h−H)q′ > 98(15/16)/(2·5040) > 0.009 while (λ²−1)q²(q+bq′) < 0.003. This proves r increases with b, so M decreases and D−L increases. Rational bisection encloses the strict length cutoff at **[53.9286102,53.9286103] m** for H=6 and **[51.4049565,51.4049566] m** for H=z. These limits apply only to the stated straight-path timing model and error sets.

The full-speed endpoints, 50 m construction and monotonicity check use an idealized water column. They are numerical design targets only. Measured sound-speed profiles, cable bending, ocean-surface variability, clock and position errors and independent path labels would all have to be checked before interpreting a failure in the field.
