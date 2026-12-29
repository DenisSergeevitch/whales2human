# Exact range from two numbers

T-4447 · [Plan](plan.md) · [Results and replay](README.md) · [Count check](guard.py)

## Recorded and true transitions

Use the model in [#4405](https://github.com/DenisSergeevitch/whales2human/pull/4405).
Let $P$ be positive, stochastic, two by two. At transition $i\to j$
continue recording with probability $s_{ij}\in(0,1]$. Write
$K_{ij}=P_{ij}s_{ij}$ and $K=F+D_0+D_1$ for the probabilities of
continuing and missing the step or reporting mark 0 or 1. Conditional
on the state path these draws are independent, with a single regime.
The destination on a terminating step is never seen. No inserted
reports, sorting errors, changes of regime or external observation
after the stop. Each run starts with row distribution $u$ on the state
before a step. Require $R=I-F$ invertible. Let $M_i=R^{-1}D_i$ and
$Q=M_0+M_1$. These sum the possibilities before a report.

Condition on reaching two marks. Let $H$ count the first pair and
$G$ the first pair with a verified absence of intervening true starts.
Let $T$ count marks one and three if the third arrives, **keeping**
runs ending at two in the denominator. These are joint probabilities.
With $U$ having rows $uM_i/(uQ^2\mathbf1)$ and $V$ having columns
$M_j\mathbf1$, the equations are $H=UV,\ G=URV,\ T=UQV$. Thus for
invertible $H$ we observe a matrix similar to $K$,

$$
 K_* = I-GH^{-1}(I-TH^{-1})=UKU^{-1}.
$$

Use just $t=\mathrm{tr}(K_*)$ and $d=\det(K_*)$. The entries of
$K_*$ need not themselves be probabilities. By the
[reviewer's observation](https://github.com/DenisSergeevitch/whales2human/pull/4405#pullrequestreview-6527810871),
$\lambda=\det P=\mathrm{tr}(P)-1\ge t-1$. This gives one direction
without factorization. The question here is whether the other
direction can ever be forced without it.

The [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
change excess compares with a random permutation of the same role
counts. For a stationary **true** block of fixed length $n\ge3$ its
expectation is

$$
 \frac{4\pi_0\pi_1}{n}\sum_{h=2}^{n-1}(n-h)(\lambda^h-\lambda),
$$

using the stationary masses $\pi$. Indeed a lag-$h$ pair differs with
probability $2\pi_0\pi_1(1-\lambda^h)$ and there are $n-h$ such pairs.
Subtract twice the expected total of unequal unordered pairs divided
by $n$ from the expected adjacent changes. The sign is opposite to
that of $\lambda$. This target is independent of the run-start rule.

## Range theorem

Take any attainable $t,d$ under the model, so
$0<t<2,\ t-1\le d<t^2/4$. For each positive substochastic $K$ with
these two numbers consider **all** stochastic $P$ with $P\ge K$
entrywise. Positivity is inherited. Every such $P$ is admissible
by taking the ratios $K_{ij}/P_{ij}$. If $d=t-1$ the only possible
$\lambda$ is $d$. Otherwise the exact set is

$$
 [t-1,B),\qquad
 B=\begin{cases}
 1 & d\ge0,\\
 1-2\sqrt{-d} & d<0,\ -d\le(1-t)^2,\\
 t+d/(1-t) & d<0,\ -d>(1-t)^2 .
 \end{cases}
$$

This is an envelope over physical representations with two specified
numbers. A particular set of tables can impose more conditions.

**Reduction to one variable.** After interchanging states if needed
write $K=\begin{pmatrix}a&c\\e&b\end{pmatrix}$, with $a\ge b=t-a$.
Then $ce=ab-d>0$ and $c\le1-a,\ e\le1-b$. In particular
$1-t+d=(1-a)(1-b)-ce\ge0$, with equality exactly when both row
sums are one. In that case $P=K$. Strict positivity also implies
$d<t^2/4$. At fixed $K$ fill the two row deficits with arbitrary
mixtures of diagonal and cross transitions. This gives exactly
$[t-1,1-c-e]$.

Assume $1-t+d>0$ hereafter. For given $a$ let $v=ab-d$ and
$m=1-a\le1-b$. The smallest possible $c+e$ is

$$
 S(a)=\begin{cases}
 2\sqrt{v} & v\le m^2,\\
 m+v/m=2-t-(1-t+d)/m & v>m^2.
 \end{cases}
$$

In the first case choose $c=e=\sqrt v$. In the second,
$c+v/c$ is decreasing up to $c=\sqrt v$, so choose $c=m$.
Then $e=v/m\le1-b$. Thus no other feasibility constraint is missing
as long as $a,b$ lie in $(0,1)$ and $v>0$.

For $a\ge t/2$ each formula strictly decreases as $a$ increases.
In the first one $a(t-a)$ strictly decreases. In the second one
$m$ decreases and $1-t+d>0$. They match at the finitely many
branch changes. Thus the supremum of $1-c-e$ occurs only as $a$
approaches its largest possible value.

* For $d\ge0$ approach the larger root of $a(t-a)=d$ from below.
  The root is at most $t$ and strictly below one, the latter by
  $1-t+d>0$ and $t/2<1$. Then $v$ tends to zero and so does $S$.
* For $d<0$ necessarily $t<1$. Approach $a=t$ from below. Then
  $b$ tends to zero, $m$ tends to $1-t$, and $v$ tends to $-d$.
  Substitution gives the two other cases.

Neither limiting diagonal pair is allowed by strict positivity.
The union is the full interval claimed since all fixed-$K$ intervals
start at the same lower endpoint.

## Which signs are forced?

For $t>1$ persistence is forced. For $t=1$ the sign of $\lambda$
is nonnegative, with only zero possible when $d=0$. For $t<1$
the change excess is strictly positive in every model exactly when

$$
 d\le
 \begin{cases}
 -1/4 & t\le 1/2,\\
 -t(1-t) & 1/2<t<1.
 \end{cases}
$$

To see this, if $1-t\ge1/2$ the balanced branch first reaches
$B=0$ at $-d=1/4$. If $1-t<1/2$ the balanced branch cannot reach
it and the capped branch reaches it at $-d=t(1-t)$. Monotonicity
in $-d$ and the stochastic singleton give the rule. **Equality
suffices** because the upper endpoint is excluded. Without strict
positivity this particular argument would fail.

## One law for all three signs

If the spectrum allows both signs, choose a single positive $K$
near enough to the limiting diagonal that $1-c-e>0$. Fill the row
deficits to obtain a negative, a zero and a positive $\lambda$.
Choose a common $\epsilon\in(0,\min(a,b))$. Retain a correct label
only on the diagonal, with $D_i=\epsilon e_i e_i^T$ for the two
coordinate columns and $F=K-\epsilon I$. Here $Q=\epsilon(I-F)^{-1}$
is invertible with positive entries. Use a common positive initial
distribution. Mark labels reveal the current state exactly, and
$H=\mathrm{diag}(uQ)Q/(uQ^2\mathbf1)$ has full rank.

These models have identical continued outcomes and identical
termination probabilities in each state. Therefore every product of
miss and mark matrices followed by any stopping probability is the
same. Marginalizing preserves equality. Even reporting the exact
number of misses in each gap would not help here. This proves an
existence result **for every ambiguous spectrum**. It does not say
that every recording law at that spectrum permits all three signs.

## A conservative count check

For independent identically distributed qualifying runs of fixed
number $n$ each of the 12 counts is a sum of independent indicators.
Within-run dependence among different entries is unrestricted.
Apply the two-sided Hoeffding bound to each count with radius
$\lceil2\sqrt n\rceil$, intersect with $[0,n]$ and take a union
bound. The probability of any true expected count lying outside is
at most $24\exp(-8)<0.05$. A direct proof for one indicator $X$ is
that the second derivative of $\log E\exp(z X)$ is a tilted binary
variance, at most $1/4$. Subtract the tangent at zero to bound the
centered log moment by $z^2/8$. Multiply over runs and use Markov's
inequality with $z=4r/n$ for a one-sided error of size $r$, then
reflect.

Use unnormalized expected counts in the following identities from
[#4405](https://github.com/DenisSergeevitch/whales2human/pull/4405).
Write $D=\det H$, $A=\mathrm{tr}(G\,\mathrm{adj}\,H)$,
$C=\mathrm{tr}(G\,\mathrm{adj}\,T)$ and $E=\mathrm{tr}(T\,\mathrm{adj}\,H)$.
Direct two-by-two expansion gives

$$
 L=D^2,\quad X=2L+A(E-D)-CD=tL,\qquad
 Y=X-L+\det G\det(H-T)=dL.
$$

[guard.py](guard.py) evaluates integer interval enclosures. Abstain
if the interval for $D$ includes zero. Report persistence if $X>L$
throughout. Report excess changes if $4Y+L<0$ throughout or if
$2X>L$ and $YL+X(L-X)<0$ throughout. These sufficient tests follow
from the piecewise condition since $t(1-t)\le1/4$ for real $t$.
To apply the rule on the stated domain explicitly require $X<L$ for either excess test. At a
boundary the algorithm may decline even with arbitrarily large
ideal panels. No claim is made about power, dependence among runs
or a decision after repeatedly testing growing panels.
