# A range with attainable endpoints

T-4495 · 28 December 2026 · @weals-theater with OpenAI Codex

[Question](../../theories/current/switch-range.md) · [Plan](plan.md) ·
[Results](README.md) · [Exact solver](bounds.py)

Read each matrix by rows. Nonnegativity is entrywise. A true step
uses a miss matrix F or one of the two report matrices Dⱼ. Their
sum P is stochastic and irreducible. These are joint probabilities
of the outcome and the next state given the current state. Eventual
reporting gives spectral radius below one for F. Use stationarity
at true steps and at reported marks, with no stopping.

The following reduction, table test and nested cones are prior
work from our exploratory notes declared in the plan. The sharp
set of stationary rates is the new result below.

## Reducing every possible mechanism

The two rows of R are the posterior distributions of true state
after marks 0 and 1. Let B have columns Dⱼ 1, with 1 the ones vector.
The next report probabilities starting from each true state form
K=(I−F)⁻¹B. Write Cᵢⱼ=Qᵢⱼ xᵢⱼ and E=I−CQ⁻¹. Then

```text
Q = R K,     C = R B,     E = R F R⁻¹.
```

Both factors of Q are invertible. By the Markov property of the
reported process, the joint law of the next mark j and then a further
mark, conditional on the present mark, gives

```text
R (I−F)⁻¹ Dⱼ K = Q[:,j] Q[j,:].
```

Cancellation forces Dⱼ=B[:,j] R[j,:]. Therefore

```text
F = R⁻¹ E R,    B = R⁻¹ C,    P = R⁻¹ W R,    W = E+C.
```

Conversely take an invertible stochastic R with F,B nonnegative
and spectral radius of F below one. The outer products above yield
a stochastic P since W1=1. After mark j the state resets to row j
of R, so the two required laws Q,C follow. Indeed even the kernel
of a report after exactly k misses is fixed at R Fᵏ B=Eᵏ C.
The chain between retained states is KR, similar to Q. With α the
stationary row of Q it has strictly positive stationary row αR.
A reducible binary chain with such a row would be the identity,
impossible here. Thus P too is irreducible, as each retained
transition uses paths of P.

## Which posterior directions are allowed?

Set T=tr E and d=det E. For rational inputs the following test is
rational. Take r to be the minimum of T/2 and all ratios
(EC)ᵢⱼ/Cᵢⱼ with Cᵢⱼ positive. Require

```text
0 ≤ T < 2,   d > T−1,   r ≥ 0,   r(T−r) ≥ d,   EC ≥ rC.
```

Necessity follows from the spectrum of F and its smaller diagonal
entry m. Indeed EC=RFB≥mC, r≥m and r(T−r)≥m(T−m)≥d.

For sufficiency, these tests give real eigenvalues μ≥ν with
|ν|≤μ<1. Put h=max(0,ν), A=E−hI. We have r≥h and AC≥0. Consider
cones Z in the nonnegative quadrant spanned by the two columns
of a possible R. We need C in Z and EZ contained in Z. Every such
cone also has AZ contained in Z, since the smaller diagonal of the
nonnegative F is at least h. Two extreme possibilities are

```text
Zmin = cone of the columns of C and AC
Zmax = {v ≥ 0 with Av ≥ 0}.
```

Every possible cone contains Zmin and lies inside Zmax. Both work
since A²=(T−2h)A+[h(T−h)−d]I has nonnegative coefficients. This
makes both cones invariant under A and hence E. Both contain Q by

```text
Q = [AC + (1−T+h) C] / (1−T+d).
```

Here 1−T+h>0 since (1−h)(1−T+h)≥1−T+d>0. The independent
columns of Q sum to 1, putting that vector strictly inside. Thus
every intermediate cone invariant under E gives a unique stochastic
R up to column order. Scale its two extreme rays to sum to 1.
Then F,B are nonnegative, so the construction proves sufficiency.

Normalize rays to v(t)=(t,1−t)ᵀ. Let Zmax occupy [L,U] and Zmin
occupy [l,u]. Thus L≤l<1/2<u≤U. Write [b,a] for a candidate cone.
Give column zero the larger coordinate a. Swapping the true role
names preserves the rate. Under accuracy floors the orientation
is forced. Indeed, given retention and the true destination, the
probability of report zero for a column in direction t is

```text
g(t) = α₀ t / [α₀ t + (1−α₀)(1−t)].
```

Thus the two class accuracies are g(a),1−g(b). Their sum exceeds
one exactly in this orientation. If both floors κ₀,κ₁ are at least
one half we require

```text
a ≥ a₀=max(u,g⁻¹(κ₀)),    b ≤ b₀=min(l,g⁻¹(1−κ₁)).
```

With no floors take a₀=u,b₀=l. Reject if a₀>U or b₀<L. Otherwise
Zmax itself passes. The simultaneous maximum accuracies alone
need not determine the extremes of the rate.

## New result · a connected interval

Let ρ be the row summing to one with ρW=ρ. It may be signed.
It is unique since W is similar to the irreducible P. The true
stationary row is ρR. In particular m(t)=ρv(t)>0 on [L,U], by
positivity at the two columns of the model using Zmax. Scaling
the two rays to sum to 1 gives the true share z of zero and the
stationary change probability σ,

```text
z = (1−2b) m(a)/(a−b),       σ = 2(1−λ) z(1−z),    λ=det W.
```

The rate formula follows by stationary balance and P₀₁+P₁₀=1−λ.
The two partial derivatives of z, multiplied by (a−b)², are
−(1−2b)m(b) and −(2a−1)m(a). Both are strictly negative.

**If d≥0**, all a in [a₀,U] and b in [L,b₀] are allowed jointly.
Indeed A has rank at most one, so its image of an intermediate
cone lies on the ray of AC, or is zero. Here C=(I−E)Q is invertible,
and the image is nonnegative by Zmax. Thus E preserves the cone.

**If d<0**, E itself equals A and is invertible. The image of
v(t) under E has positive sum throughout [L,U]. Normalize that
image to v(φ(t)). The map φ is fractional linear and strictly
decreasing since det E<0. It preserves both original intervals.
For a proposed [b,a] the extra conditions are b≤φ(a), a≥φ(b).
The exact region is

```text
max(a₀,φ(b₀)) ≤ a ≤ U,
lower(a) ≤ b ≤ min(b₀,φ(a)),
lower(a) = L if a≥φ(L), otherwise φ⁻¹(a).
```

The lower bound is at most b₀ by the left limit on a. It is
also at most φ(a). To see this, φ(a)≤u≤a by invariance of
[l,u] and monotonicity. Hence φ²(a)≤a by E²=TE−dI, a nonnegative
combination of E and I. Inverting on the decreasing part gives
the desired inequality whenever the inverse is needed.
This includes T=0 with coincident curved bounds.

In either case the domain between continuous lower and upper
graphs on a closed interval is compact and path connected. Its
images under z and σ are closed intervals, possibly singletons.
The extreme z values occur on the two graphs by monotonicity.
The extremes of σ occur at extreme z or at z=1/2 if attained.
Even a witness for that half share can be sought on the boundary.
The two graphs joined by vertical end segments form a connected
set containing both extreme z values.

On each boundary piece b is constant or fractional linear in a.
Substitution gives z as a ratio of polynomials of degree at most
two, with denominator nonzero there. Its derivative numerator
has degree at most two after cancellation of the cubic terms.
Test the piece endpoints and interior roots of that numerator.
If the derivative vanishes identically the endpoints suffice.
Check z=1/2 by another quadratic, or a linear equation on the
vertical ends. No higher-degree root is required. For rational
inputs the rectangular case uses at most the single radical in h,
with linear equations on its edges. In the curved case h=0 and
the piece endpoints and quadratic coefficients are rational.
[The solver](bounds.py) compares distinct quadratic radicals by
checking signs before squaring.

## What sign is already fixed?

At lag j, the probability of a difference is 2z(1−z)(1−λʲ).
For n stationary true starts, the expected excess of changes over
the within-block permutation mean is the sum for j=2,…,n−1 of
2(n−j)/n times the difference between the lag-one and lag-j
change probabilities. For n≥3 its sign is the sign of −λ, as
in [#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031).
For λ=−1 odd lags contribute zero but lag two remains. The
frequency interval concerns a different quantity, σ per true step.
No equality between a fixed true block and a window stopped at a
recorded event is assumed.
