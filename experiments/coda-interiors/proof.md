# Where can the forecasts disagree?

[T-4101](../../theories/current/coda-interiors.md) · [replay](README.md) ·
[initial plan](plan.md) · [follow-up](oracle.md)

## 1. What the three-length equality tests

Let x(m,j) be mean log gap j in calls with m gaps, and let
C(m,j)=x(m,j−1)−2x(m,j)+x(m,j+1). For a complete array of lengths
3 to M, M ≥ 5, put p=j−2 and q=m−j−1. The contrasts form a triangle
with p,q ≥ 0 and p+q ≤ N=M−3. Write its entry as D(p,q).

The prediction E for a new interior entry is the sum of its two
predecessors less their shared predecessor. If exact throughout, then

    D(p,q) = D(p−1,q) + D(p,q−1) − D(p−1,q−1)
           = D(p,0) + D(0,q) − D(0,0).

The second equality follows by induction on p+q starting with either
axis. Thus E is exact if and only if D(p,q)=A(p)+B(q). Given such
A and B, take sequences f and g with second differences A(j−2) and
B(j−2), obtained recursively from any two initial values. Subtracting
f(j)+g(m+1−j) from x(m,j) leaves zero second differences on every
length. This remainder is exactly one affine function per length.
Conversely all those functions cancel in C. The decomposition is
nonunique. This is a statement about a complete array of means.
A collection of noisy temporal forecasts with missing cells cannot
prove or disprove that identity at the population level.

## 2. A non-flat family that the interior alone cannot tell apart

Linearly stretch a profile z of m−1 log gaps onto m points. At the
jth point the new value is

    [(j−1) z(j−1) + (m−j) z(j)] / (m−1).

Drop terms with zero coefficients at the ends. Taking a second
difference gives the R prediction

    [p D(p−1,q) + q D(p,q−1)] / (p+q+2).

Now suppose E is exact throughout. For R also to be exact at all
interior cells p,q ≥ 1 we need and suffice to have

    [(p+2) A(p) − p A(p−1)] + [(q+2) B(q) − q B(q−1)] = 0.

Each p from 1 to N−1 pairs with q=1, and each q pairs with p=1.
Hence the brackets are constants U and −U respectively. Solving the
first recurrence after subtracting U/2 multiplies the previous
deviation by p/(p+2). The second works with −U/2. Their constants
cancel, giving the complete family

    D(p,q) = K/[(p+1)(p+2)] + L/[(q+1)(q+2)].

The two extreme cells (N,0) and (0,N) remain free. Neither appears in
an interior comparison. With these two cells set to the formula too,
a concrete family of log gaps is

    x(m,j) = a(m) + b(m) j − K H(j−1) − L H(m−j),

where H(n) is the nth harmonic number and H(0)=0. Its second
differences give D directly. Scaling a log profile down preserves the
equalities, so the construction works with arbitrarily small deviations
from affine log pace.

**A missing comparison matters.** R can also predict the two outside
contrasts at m=4 from m=3. If R must be exact at (0,1) and (1,0) too,
then 2 A(0)−U=K=0 and 2 B(0)+U=L=0. Asking R for the outside
contrasts at the last length also fixes the two remaining free values
to zero. Only affine log profiles survive exact agreement throughout.
This observation suggests measuring early boundary contrasts directly
in a new sample. The empirical scores here cover the planned interior
positions.

[Exact checks](overlap.txt) use one basis vector at a time, explicit
interpolation and rational elimination. The space of possible D has
dimension 2N+1 under E, and dimension four under E and interior R
together, for each maximum length 5 through 15. The first two synthetic
counterexamples are j⁴+(m+1−j)³, which E gets right, and recursive
stretching of the three-point profile (0,1,0), which R gets right.
They disagree at m=5 by 161/2 and 1 in absolute log contrast. These
are artificial numbers chosen for exact arithmetic.

## 3. What changing the offset can fix

For the forward task let Y=x₄−x₃ and Z=x₃−x₂. Predict x₄ by
x₃+b Z+a. Every date d can have its own offset. For fixed b its
best possible offset under squared loss is the observed date mean
of Y−b Z. Completing the square gives

    loss(d) = C_d − 2 b G_d + b² A_d + [a − mean_d(Y−b Z)]²,

where A_d, G_d and C_d are the variance of Z, covariance of Y with Z
and variance of Y within that date, all with divisor n. Average dates
equally in each year and then years equally. With a single offset per
year the minimum adds the within-year variance of the date means.
Singleton dates have zero date minimum. All these fits use the target
answers, so they bound what is possible.

Write A,G,C for the same weighted means of A_d,G_d,C_d. Let T
be the error of using just x₃, the weighted second moment of Y. With
free date offsets and one common b, tying or beating T is possible
precisely between

    [G − sqrt(G² + A(T−C))]/A    and    [G + sqrt(G² + A(T−C))]/A.

Here A is positive and T ≥ C. With date-specific coefficients all at
least c, minimise on each date by choosing max(c,G_d/A_d). If A_d=0,
then G_d=0 and any slope gives C_d after centring. This constrained
minimum is continuous and nondecreasing in c. Bisection therefore
finds the largest permissible c on [0,1]. These are attainable
finite-sample bounds before rounding.

[oracle.py](oracle.py) computes the quadratic minima. [check.py](check.py)
uses within-date pair differences for b=1, exploiting the identity
that variance with divisor n equals the sum of all unordered squared
pair differences divided by n². It then finds interval boundaries
by centring the raw residuals and trying slopes directly. Both
computations condition on the same graded rows. Neither covers a
different adjustment chosen from the individual call's prefix.
