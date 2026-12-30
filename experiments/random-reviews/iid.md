# Can identical independent reviews shorten the tail?

T-4421 · Performed by: @weals-theater with OpenAI Codex

[Post hoc plan](iid-plan.md) · [Main proof](proof.md) · [Profile test](weights.md)

Yes, at the critical exponential rate with answer-dependent
stopping. Suppose the answers on one gap are independent with a
**common** unknown yes probability $p\in[0,e]\cup[1-e,1]$.
Keep unbiasedness for the true bit and a uniform second-moment
bound. Put $a=\tfrac12\log((1-e)/e)$,
$\lambda=2\sqrt{e(1-e)}=\exp(-C)=1/\cosh a$.

At the rate s in the table, consider either a uniform tail
$\Pr(T>n)=O(\exp(-sn)(1+n)^b)$ or a uniformly finite moment
$\mathbb E[\exp(sT)/(1+T)^d]$. Each column gives an exact
condition, including failure at equality.

| Survival rule and laws | s | Tail | Moment |
|---|---|---|---|
| Answer-dependent, independent common bias | $2C$ | $b>0$ | $d>1$ |
| Answer-dependent, full conditional class | $2C$ | $b>1$ | $d>2$ |
| Common on words of equal length, either class | $C$ | $b>1/2$ | $d>3/2$ |

The [profile test](weights.md) covers the full class, so it
also supplies the common-survival construction. We prove the
independent-law lower bounds and the remaining construction here.
No assertion about arbitrary sparse charges for independent votes.

## The odd part of the mean

Use the [stopped-word expansion](proof.md#why-faster-exponential-moments-cannot-work).
Parameterize $p=\exp(\theta)/(2\cosh\theta)$. A word of n signs
with sum S has density $\exp(\theta S)/\cosh^n\theta$ relative
to the fair law $*$. On each word integrate over private coins
to obtain its probability t of stopping exactly at n, and its
output and squared output integrals y and m on that event.
Thus $y^2\le tm$. Define

$$
 M_n=\lambda^n\mathbb E_*[\cosh(aS)m],\qquad
 D_n=\lambda^n\mathbb E_*[\cosh(aS)t].
$$

These are the second-moment and stopping masses averaged over
the two boundary laws. Here $D_n$ denotes an actual mass. We have $\sum M_n<\infty$.
For general survival let $G_n=\lambda^{-2n}D_n$.
For common survival let $G_n=\lambda^{-n}D_n/\sqrt{1+n}$.
In the latter case t is constant on n-letter words and equals
$D_n$, by subtracting successive survival probabilities.

Suppose the tail or moment holds at its proposed cutoff power.
The tail implies bounded $G_n$, since a stop at n requires
$T>n-1$. The moment implies $\sum G_n/(1+n)<\infty$.
In either case $G_n$ is at most polynomial.

Consider the formal mean
$$
 F(z)=\sum_{n\ge0}(\cosh z)^{-n}\mathbb E_*[\exp(zS)y].
$$

It is analytic near each real $\theta$ with $0<|\theta|\le a$.
For general survival use
$\mathbb E_*[\cosh(aS)|y|]\le\lambda^{-n}\sqrt{M_nD_n}$.
At $|\mathrm{Re}\,z|\le a+\delta$ the numerator is bounded
in absolute sum by twice this quantity times $\exp(n\delta)$.
Choose $\delta>0$ small enough that $\exp(\delta)<|\cosh z|$
throughout a neighborhood of the point in question.

For common survival use Cauchy–Schwarz with weight $\cosh(aS)$.
The numerator is bounded in absolute sum by

$$
 \sqrt{\lambda^{-n}M_n D_n}
 \left(\mathbb E_*\frac{\exp(2\mathrm{Re}(z)S)}{\cosh(aS)}\right)^{1/2}.
$$

With $u=\max(0,2|\mathrm{Re}\,z|-a)$ the expectation is at most
$4\cosh^n u$, by bounding its integrand by $2\exp(u|S|)$.
At the real point $u\le|\theta|$, so
$\sqrt{\cosh u}/|\cosh z|<1$ there and in a small disk.
Thus both series converge locally absolutely and uniformly.
Agreement with the required mean just outside the endpoints
forces $F(\theta)-F(-\theta)=1$ for $0<\theta<a$ by analyticity.

For $0<\theta<a/4$ take the odd part in each numerator.
Use $|\sinh(\theta S)|\le\theta |S|\exp(\theta |S|)$.
For general survival this is bounded by $K\theta\cosh(aS)$.
For common survival the expectation in the preceding display
with numerator replaced by $\sinh^2(\theta S)$ is at most
$K\theta^2/\sqrt{1+n}$. Indeed each fair point probability
is at most $\sqrt{2/(1+n)}$ and $\sum_{l\in\mathbb Z} l^2
\exp(-a|l|/2)<\infty$. Constants K may depend on e.
In both cases, with $x=1/\cosh^2\theta$, this gives

$$
 1\le K\theta\sum_{n\ge0}x^{n/2}\sqrt{M_n G_n}.
$$

But $\theta^2\sum x^nG_n$ stays bounded as $\theta\downarrow0$.
For bounded $G_n$ use the geometric series. Otherwise use
$(1+n)x^n\le1/(1-x)$ and the assumed summability.
Every finite prefix on the right tends to zero, and
Cauchy–Schwarz bounds the rest by a constant times the square
root of the remaining sum of $M_n$. This contradiction proves
both lower bounds. No assumption on stopping at fair votes
was required.

## Spend the long reviews on selected ties

Choose any $l>1/2$ and $0<v<C/(2a)$. Let $S_j$ be the sum of
the first j signs. Use one private uniform U and the survival
rule $T>n$ iff $U\le 1/h_n$, where

$$
 h_n=\max_{0\le j\le n}\frac{\lambda^{-j}\exp(2a|S_j|)}{(1+j)^l}.
$$

For even n retain a tie $S_n=0$ only if
$|S_j|\le 1+v(n-j)$ for all $0\le j\le n$. Call this event
$B_n$. Let $c_n$ be its probability conditional on a fair tie.
This fraction can be computed by counting paths, and conditional
on a tie every common bias with $0<p<1$ gives the same fraction.
Include $B_0$ with $c_0=1$. Output

$$
 Y=\tfrac12+\tfrac12\sum_{n\ge0,\ n\ \mathrm{even}} Z_n,\qquad
 Z_n=\mathbf1\{T>n\}\,h_n\,\mathbf1_{B_n} X_{n+1}/c_n.
$$

Here $X_{n+1}$ is the next sign. Only reached terms are needed.

**Acceptance stays positive uniformly.** Read a tied word
backwards. After k reversed signs at absolute sum u, the chance
of increasing this sum by one is $(n-k-u)/(2(n-k))$ for $u>0$,
at most one half. At zero the next absolute sum is one.
Couple to an ordinary fair walk by using the same uniforms for
outward moves. The absolute bridge stays no higher than the
absolute walk. At equality the transitions preserve this order,
and unequal positions differ by at least two by parity.
Thus $c_n$ is bounded below by the probability of a fair walk
staying inside $|S_k|\le1+vk$ forever. In fact $c_n$ tends to
this bound since, for any fixed length, the first reversed signs
converge in law to fair independent signs by sampling without
replacement from balanced signs.

This lower bound is positive. Force a fixed alternating prefix
of large even length L. For k further fair signs the probability
of violating $1+v(L+k)$ is at most $2\exp(-v(1+vL)-kv^2/2)$
using $\cosh(v)\le\exp(v^2/2)$ for their exponential moments.
Summed over $k\ge1$ this is below one half for sufficiently large L.

At $e=1/5$, $v=1/8$ the limiting acceptance is between
0.007528805 and 0.007528806. The code counts ordinary fair paths
through depth 4096. The probability of any later violation is
at most $\sum_{k>4096}2(128/129)^k$ by the same exponential
bound with $L=0$ and $\exp(1/128)\ge129/128$.

**Work.** The function $\exp(-2a|S_n|)$ has largest expectation
at either boundary bias. Indeed the mass of $|S_n|$ relative to
the fair law is proportional to $\cosh(\theta |S_n|)$.
The likelihood ratio $\cosh(|\theta|s)/\cosh(as)$ increases
for $s\ge0$ when $|\theta|\ge a$, by differentiation, so its
covariance with a decreasing function is nonpositive.
The endpoints $p=0,1$ follow by continuity. At a boundary law,
tilting back to fair signs and using the fair point bound gives

$$
 \mathbb E\exp(-2a|S_n|)
 \le\lambda^n\mathbb E_*\exp(-a|S_n|)
 \le K\lambda^n/\sqrt{1+n}.
$$

Thus $\Pr(T>n)\le K\lambda^{2n}(1+n)^{l-1/2}$.
Choose $l$ arbitrarily close to $1/2$ from above to obtain
the claimed tails and moments, summing moment increments as
in the profile test.

**Mean and variance.** Integration over U cancels the factor
$h_n$. Thus $\mathbb E|Z_n|=\Pr(S_n=0)$ and independence of
the next sign gives

$$
 \mathbb E Y=\tfrac12+\tfrac{2p-1}{2}
    \sum_{k\ge0}\binom{2k}{k}[p(1-p)]^k
 =\tfrac12+\frac{2p-1}{2|2p-1|}.
$$

The series converges absolutely and uniformly. On $B_n$,
$h_n\le K\lambda^{-n}/(1+n)^l$. Indeed the ratio of each
candidate at j to $\lambda^{-n}/(1+n)^l$ is bounded by
$\exp(2a)\exp(-(C-2av)(n-j))(1+n-j)^l$.
Consequently

$$
 \mathbb E Z_n^2=\mathbb E[h_n\mathbf1_{B_n}]/c_n^2
 \le K(1+n)^{-l-1/2}.
$$

For $m<n$ integrate over U using nesting. Given a tie at m
the probability of a tie at n is at most $\lambda^{n-m}$.
Hence $\mathbb E|Z_mZ_n|\le(c_m/c_n)\lambda^{n-m}\mathbb E Z_m^2$.
Both diagonal and cross terms are summable uniformly.

## A change in accuracy breaks this construction

With truth one and $e=1/5$, let only the first answer have
probability $1/5$ of error, all later answers correct.
The first sign determines the initial score. Only a wrong
first answer allows another contribution, at $n=2$ with
$c_2=1$. Its conditional mean is one half. The total mean is
$9/10$ despite independence and the conditional error bound.

[Finite checks](iid.py) also give mean $49/50$ if the second
answer has error rate $1/5$ after a correct first answer and zero
otherwise. The conditional ceiling still holds.
Run `python3 -IB iid.py` and compare [iid.txt](iid.txt).
The construction proves a rate. It does not bound the practical
cost of counting admissible paths or calibrating a common bias.
