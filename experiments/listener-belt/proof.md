# What the interval covers

[T-4396](https://github.com/DenisSergeevitch/whales2human/pull/4396)
· [Design and decision](plan.md) · [Results and replay](README.md)

### Why the fitted gain can be negative even at zero association

Let D_i be the mean sign on date i. Let M_i be the average D on the
other ten dates. Every design cell is balanced across the three inputs.
The intercept is 1/2, both history slopes are 5/44 and the new slope
is b_i = 5 M_i / 44. Indeed the unpenalized x coefficient per date is
D_i / 8. Dividing by 1.1 accounts for the penalty. The largest possible
deviation from 1/2 is 15/44, so clipping does nothing.

Expanding the two squared losses gives the gain on the held date,
averaged over its rows,

    g_i = 4 b_i (D_i / 8) − 2 b_i²
        = (55 M_i D_i − 25 M_i²) / 968.

Dates are independent and m = 2p−1 is their common mean sign. Thus
E[M_i D_i] = m². In E[M_i²] the extra term is the sum of ten training
variances divided by 100. Every date trains ten folds. If v is the
variance of the final date's mean sign, the expected refitted gain is

    G(p,v) = [30 m² − (25/110) (10 (1−m²) + v)] / 968.

Even when m is zero, a fitted slope usually spends some predictive
accuracy on training noise. This estimand includes that cost. It is
different from the gain obtained by knowing the true population slope.
If dates share a sign, both the training variance and the expectation
of the cross term can change. In particular a positive gain on the
paired-date stress test can come from predicting the held sign using
its training twin despite zero marginal cue association.

### Which laws of the last date are possible?

Let K count the positive signs on the final date. Its mean must be
10p. Conversely, after sampling any such K on {0,…,10}, choose the K
positive positions uniformly among ten. This realizes the marginal p
in every position and leaves all fitted scores unchanged for given K.
There is no need to observe exchangeability between blocks.

The largest variance of K occurs when all mass sits on 0 and 10
because K² ≤ 10K, with equality only at the two ends. For
a = floor(10p), the integer identity (K−a)(K−a−1) ≥ 0 is tight on
a and a+1. It gives the least variance at those nearest integers.
A point mass suffices at integral means. With d = 10p−a, this gives

    d(1−d)/25 ≤ v ≤ 4p(1−p),

since D on the final date is K/5−1. Mixtures achieve every
intermediate variance. These bounds are exact at fixed p. At a range
of p values, the lower gain curve is minimized nearest 1/2. For the
upper gain curve, −d(1−d) is convex between successive tenths.
Testing the ends of each such segment suffices for its maximum.

### An exact upper tail with an unknown last-date law

Let J count positives among the ten one-block dates. It is binomial
with size ten and probability p, independent of K. Treating J+K
as binomial requires additional assumptions. Instead give each date
one vote in Z/10 = J+K/10. For threshold z = 10a+b with 1 ≤ b ≤ 10,

    P(Z ≥ z) = P(J > a) + P(J = a) P(K ≥ b).

The upper bound for the last factor is min(1,10p/b). When the mean
is below b, place mass on 0 and b to achieve it. Otherwise put the
whole distribution on b through 10, with the required mean.
Thus the bound is sharp for this test even if the maximizing law
changes from one threshold to another. At z=0 the upper tail is 1.
For the other tail replace (p,z) by (1−p,110−z).

Both the binomial count and the maximum chance of reaching b increase
stochastically with p. One can couple them using fixed independent
uniform draws as p increases. The upper envelope is therefore
nondecreasing in p, and the reflected envelope nonincreasing.
Both are nonincreasing with the extremeness of their observation.

At the true p and any allowed law the upper envelope dominates
the actual upper tail. The probability that the envelope falls
below 1/40 is at most 1/40, by taking the smallest threshold at
which that happens. Apply the same argument to the reflected tail.
The union bound leaves p inside the inverted interval with
probability at least 19/20. Outward rounding can only add coverage.
On this event the range of G includes its true value. This last
projection may be conservative. It need not use the tightest
possible acceptance set for G itself.

### Checking every last-date law

The [second plan](precision-plan.md) compares expected widths.
The width using J alone does not depend on the distribution of K.
The mean width using Z is linear in that distribution. At fixed p,
any law with at least three support points can be perturbed in both
directions on three of them while preserving total mass and mean.
Move until one point vanishes. At least one direction cannot
decrease the objective. Repeating leaves at most two support points.
This also covers p=0 and p=1 by point masses.

For support a < b write p = ((1−t)a+tb)/10, with t between 0 and 1.
For each of eleven independent choices use b with probability t.
On the final date the choice is K. On each other date the choice
divided by ten is that date's Bernoulli probability. Marginally
these ten signs are independent with probability p.

Conditional on i choices of b out of eleven, the final date has b
with probability i/11. Given its choice, the remaining ten signs add
as two binomials. This gives coefficients for both expected widths
in the basis C(11,i) t^i (1−t)^(11−i). Every denominator coefficient
is positive. The ratio is a weighted mean of coefficient ratios,
using those basis functions times the denominator coefficients as
weights. Its maximum cannot exceed their maximum. Each endpoint
gives an attainable lower bound on that maximum.

To split a segment in half, repeatedly average neighboring
coefficients. The first element at each step gives the new left
coefficients and the last in reverse gives the right. To see the
left rule, choose i of eleven positions with chance u per position
and then keep each of those independently with chance 1/2.
Conditional on i, averaging i times gives the mean coefficient at
the number kept. Its unconditional law uses t = u/2. The reflected
argument gives the right half. All bounds and comparisons use rational
arithmetic. Twelve distinct checks per original interval determine
both polynomials through degree eleven.

### When can the interval exclude zero on the positive side?

This argument follows [@siriusfreak's independent review](https://github.com/DenisSergeevitch/whales2human/pull/4396#pullrequestreview-6527710094).
With the greatest permitted variance v = 1−m² the lower gain curve is

    (65 m² − 5) / 1936.

It is positive exactly when 13(2p−1)² > 1. On the high side of
one half the threshold lies strictly between 0.63 and 0.64−2⁻⁴⁸.
For J = 10 or Z ≥ 101 the upper tail at p = 0.64 is at most
0.64¹⁰ < 1/40. The inverted lower p endpoint therefore exceeds the
threshold even after rounding down. Reflect to cover J = 0 or Z ≤ 9.

For J ≤ 9 or Z ≤ 100 the respective upper tail at p = 0.63 is
at least p¹⁰ + 10p⁹(1−p)p = p¹⁰(11−10p) > 1/40. Use K = 10 with
probability p for the second contribution when J = 9. Thus the
lower p endpoint is at most 0.63. By reflection the upper p endpoint
is at least 0.37 for J ≥ 1 or Z ≥ 10 respectively. Hence every
remaining interval meets [0.37, 0.63] and has nonpositive lower gain.

J obtains a strictly positive lower endpoint just at J = 0 or 10.
Z does so just at Z ≤ 9 or Z ≥ 101. Their probability difference
in favor of J is exactly

    P(J = 10, K = 0) + P(J = 0, K = 10).

No independence is required for this comparison. With all signs
independent the loss is 2[p(1−p)]¹⁰. With ten independent small dates
and one independent copied sign it is p¹⁰(1−p)+(1−p)¹⁰p. These
are losses in the chance of a positive lower endpoint, even though
Z has smaller expected width. [Check each cell](power.py).
