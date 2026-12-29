# Sharp limit conditional on a specified coverage C

[Follow-up plan](coverage-plan.md) · [Inversion](proof.md) ·
[Time laws](separation.md) · [Independent check](check-coverage.py)

**The largest possible separation, as a supremum, is**

```text
2/3                            for 0 < C ≤ 1/2,
2C(1−C)/(1−C(1−C))            for 1/2 < C ≤ 1.
```

At C=1 it is zero. At every smaller C the bound is strict for
a single pair. It is approached even with additive true means
and equality of all observed time and mark distributions within
each pair. This strengthens the uniform bound after review of
the original argument.

## Upper bound

Keep the notation and hypotheses of the [proof](proof.md).
At fixed retained law and C we know w and R. Put z=|2−R|>0.
Because w_i=C⁻¹ π_i d_i and w₀ a=w₁ b=c, we get

```text
|1−r_i| = z π_i,       π_i ≥ C w_i.
```

Thus any two compatible values of π₀ lie in the same interval
of length 1−C. Their smaller shares min(π₀,π₁) differ by at
most the same amount. Write these smaller shares as 0<v≤u≤1/2.
With f(x)=x(1−x) the true change rate as a function of the
smaller share x is

```text
σ(x) = 2 f(x)/(1 ± z f(x)),
```

using plus for positive λ and minus for negative λ. This follows
by substituting r_i into the formula for σ. The sign of λ is
fixed by R. In the minus case r_i>0 forces z<1/(1−v). The
difference of rates is

```text
2(f(u)−f(v)) / ((1 ± z f(u))(1 ± z f(v))).
```

For u>v this is strictly less than the minus case at the limiting
z=1/(1−v), namely 2(f(u)−f(v))/(1−v−f(u)). The denominator is
positive. For fixed v this increases in u. Put d=1−C and use
u=min(1/2,v+d). Where u=1/2 the expression is
2(1/2−v)²/(3/4−v), decreasing in v. Where u=v+d it is
2d H/(1−d H), with H=(1−2v−d)/(1−v)². Here
H′=−2(v+d)/(1−v)³<0. Both pieces join continuously.
The limit as v tends to zero gives the stated bound. Equal
shares give zero difference, and C=1 forces identical shares.

## Matching whole observations for every 0<C<1

Put p=min(1/2,1−C) and 0<e<min(p,C). Use the two true stationary
vectors π=(p,1−p) and π=(e,1−e). Set w₀=e/(2C), w₁=1−w₀.
In each model take

```text
d_i = C w_i/π_i,        P₀₁ = π₁/(1−π₀π₁),      P₁₀ = π₀/(1−π₀π₁).
```

The retentions lie strictly between zero and one since
C w₀=e/2<e and C w₁=C−e/2<1−p. All transition probabilities
are strictly positive. The designated shares and C follow by
substitution. Both models have a=−1/(C w₀), b=−1/(C w₁)
and r_i=1−π_i. In the [common transform construction](separation.md)
use the same emission matrix as there and

```text
u = e,     v = 1−e,     U = (1−p)(1−e),    V = pe.
```

Here u,v denote off-diagonal means as in that construction.
Take (x,y)=(1−e,e) in the first model and (1−p,p) in the second.
Then r₀ x=U and r₁ y=V in both. The two values of ℓ are f(e)
and f(e)(1−f(p))/(1−f(e)), both positive and at most f(e).
Hence the exponential mixtures are valid. The common A and B
give the same retained kernel transform at every argument, so the
complete measured laws agree. Their change rates are
2f(p)/(1−f(p)) and 2f(e)/(1−f(e)). Letting e decrease to zero
proves sharpness.
