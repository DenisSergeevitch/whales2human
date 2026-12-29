# When must both kinds of check occur in the same window?

28 December 2026 · T-4317 · Performed by: @weals-theater with OpenAI Codex

[Length plan](free-plan.md) · [Same-window addendum](quota-plan.md) ·
[Earlier cost constraint](mixed-length.md) ·
[Exact checks](free.py) · [Output](free.txt) · [Ten-mark schedules](schedules.md)

## Result

Let $r\ge2$ and $n=2r-1$. Use the [primary model](README.md) with one
stationary two-state regime per window. We know exact probabilities for
the same mixture in every design. There are at most $r$ distinct levels
of the second true eigenvalue $\lambda$ among regimes with nonzero
retained lag-one label covariance. Allow arbitrary finite mixing within
levels **and invisible regimes with no restriction on their levels**.
The question is whether any visible negative and any visible positive
level occur. Zero is neutral.

Ask one error-free question per selected interior gap. One question
asks whether the number of omissions is even (including zero). The
other asks whether it is zero. The two questions cannot be asked of the
**same gap in one window**.

In any given window write $a,p$ for the numbers of adjacency and parity
questions. Fix an integer $J\ge0$. Allow **every** design satisfying
$\min(a,p)\le J$ in each window. Either type may dominate, with no price
limit. At $J=0$ we can combine the laws of windows fully checked for
parity and other windows fully checked for adjacency. At unrestricted
$J$ all combinations at distinct gaps are available.

**The exact minimum number of retained marks per window is**

$$
 n+2g+3+2(g\bmod 2), \qquad g=\max(r,n-J).
$$

| Visible levels at most | $J=0$ | $J=1$ | $J=2$ | $J=3$ | No limit |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2 | 14 | 10 | 10 | 10 | 10 |
| 3 | 20 | 16 | 16 | 16 | 16 |
| 4 | 26 | 22 | 22 | 18 | 18 |
| 5 | 32 | 28 | 28 | 24 | 24 |

* Even with both kinds available across separate windows, $J=0$
  requires $3n+5=6r+2$. The [parity construction](compact.md)
  or [adjacency construction](https://github.com/weals-theater/whales2human/blob/994e9e647f1cae613c6b1eaf9c7b3f31e1d76966/experiments/regime-audits/sharp.md)
  alone suffices at that length.
* Without a limit the length is $4r+2$ at even $r$ and $4r+4$ at
  odd $r$. Attaining that shortest length first requires $J=r-1$
  at even $r$ and $J=r-2$ at odd $r$.
* All upper bounds follow from the
  [mixed construction](mixed-length.md) with $t=\min(J,r-1)$.
  Its two maximum count vectors are $(0,2t)$ and $(n-t,t)$.
  Here $n-t=g>t$, so the stated formula applies. Thus **at most n
  checks already attain each length**, and the [menu theorem](mixed.md)
  precludes fewer. The earlier length proofs fixed the offers or
  minimized price first. The same-window extension was derived after
  checking the unrestricted length argument.

Only necessity requires proof. Set $N$ to one fewer than the stated
minimum. We show two finite mixtures with both signs versus only positive
levels can agree on **every** available law at this length. Shorter laws
follow by summation. The proof gives existence for sufficiently small
level spacings, without an explicit spacing or pair of weight tables.

## A family for testing necessity

Use the basis with columns $(1,1)^\top,(1,-1)^\top$. Set $Q$ to
$\operatorname{diag}(1,0)$. The initial row and final column extract
entry 11. In this lower-bound family we recenter the notation for $M$.
Use retained operators $Q/2\pm M$ for labels one and zero.
Write

$$
 M=\begin{pmatrix}-z&v\\w&z\end{pmatrix},\qquad
 K=\begin{pmatrix}A&x\\y&d\end{pmatrix},\qquad H=Ad-xy.
$$

Put $\tau=A+d$, $h=vw$, $T=-z^2-h=\det M$ and $E=vy-wx$. Restrict
to $\operatorname{tr}(MK)=0$, so $vy+wx=-z(d-A)$. This and zero trace
of $M$ persist under simultaneous conjugation. We have

$$
 E^2=z^2[(d-A)^2+4xy]+4Txy,\qquad
 v=\frac{-z(d-A)+E}{2y},\qquad
 w=\frac{-z(d-A)-E}{2x}.                                      \tag{1}
$$

Take $F=2K^{-1}-I$, $R=I-F$, $D_1=R(Q/2+M)$ and $D_0=R(Q/2-M)$.
The true matrix $P=I-R(I-Q)$ has second eigenvalue
$\lambda=1-R_{22}=-G/H$, where $G=H-2A$.
The covariance of consecutive retained ones equals $h$, directly
by subtracting $(Q/2+M)_{11}^2$ from the 11 entry of $(Q/2+M)^2$.

At $K=\operatorname{diag}(8/5,2)$ and $M=0$ all physical entries
of $F$ equal $1/8$ and those of each $D$ equal $3/16$. In a small neighborhood all
remain positive with row sums of $F$ below one. $P$ fixes the first
basis column. Hence all laws are valid, retention is eventual and
the uniform physical distribution is stationary in retained time.

Choose small positive $x,y$ in open intervals bounded away from zero,
$A$ near its central value and $d$ near $2+xy/A$.
Keep $z,w$ small and solve for $v$ by the trace constraint. Shrink the
ranges so the open family stays admissible. For each such $K$, both
signs of $E$ occur for sufficiently small positive $T$ and small $z$.
They also occur near $T=0$ at any sufficiently small nonzero $z$.
At $h=0$ both $v=0$ and $w=0$ are available, and at nonzero small $z$
one may cross $T=-z^2$ on either branch since $d-A$ stays nonzero.

## Restrictions on observable polynomials

Between label operators put $I$ for no check. An even
answer inserts $K/2$ since
$(I-F^2)^{-1}D_i=(K/2)R^{-1}D_i$. Adjacency inserts $R=2(I-K^{-1})$. Opposite
answers use the differences from $I$. Expand each probability into
words in $N$ copies of $Q$ or $M$, with each interior gap either
empty or containing one $K$ or $K^{-1}$. Adaptive questions add nothing
to equality of all these laws. Fix the external randomization.
Each compatible transcript specifies its retained word, queried
positions, kinds and answers. Its probability is the corresponding
fixed-design probability. Then average over the randomization.

Put $B=N-1$.
Multiply any affine combination of probabilities by $H^B>0$.
The resulting polynomial obeys four linear restrictions.

**Normal form and degrees.** Ordinary degrees in $M,K$ are at most
$N,2B+N-1$. Invariance under simultaneous diagonal conjugation gives
a unique expansion in

$$
 T^i z^l E^e A^j d^k H^p,\qquad e=0,1.                      \tag{2}
$$

Indeed each coordinate path pairs off-diagonal factors into
$vw,xy,vy,wx$. Substitute $-z^2-T,Ad-H,[-z(d-A)\pm E]/2$
and use (1). For uniqueness $A,d,H$ vary on an open set. Then $T,z$
vary on an open set with both signs of $E$. Hence the two polynomial
parts vanish separately in any zero representation. The same holds
on $G=0$ after fixing $H=2A$, since $A,d$ still vary on an open set
with $d>2$.

**Weights.** Give the variables the following additive weights.

| Variable | T | z | E | A | d | H |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| $\mu$ | 2 | 2 | 1 | 0 | 0 | 0 |
| $\kappa$ | 0 | 0 | 1 | 0 | 2 | 2 |

Every surviving monomial satisfies

$$
 \mu\ \ge\ |\kappa-2B|.                                      \tag{3}
$$

Before substitutions count occurrences of coordinate 2 at entries
of $M$ for $\mu$ and of $K$ for $\kappa$. Each $H$ contributes
two to $\kappa$. For an inverse entry cleared by one $H$, its
adjugate entry contributes two minus the number of its indices
equal to 2. Thus $\kappa-2B$ counts contacts with coordinate 2 at
$K$ gaps positively and at inverse gaps negatively. Every such contact
uses a distinct side of an $M$ mark because $Q$ has only entry 11.
This proves (3) on each path. Replacing $M_{11}$ by $-z$ raises
$\mu$. Each further substitution, including (1), preserves or increases
both $\mu+\kappa$ and $\mu-\kappa$.

**Within-window quota.** In (2) let $u=p-B$ be the Laurent power of
$H$ before clearing the denominator. The exponent $p$ here is unrelated
to the earlier count of parity questions. Set $\rho=u+j$. Then every
surviving term has

$$
 u\ge -J\qquad\text{or}\qquad \rho+k+e\le J.                  \tag{Q}
$$

Indeed if a word uses $c$ copies of $K$ and $a$ of $K^{-1}$,
$\min(c,a)\le J$. One may clear its denominator by $H^a$. The
reductions above introduce no new denominators in $H$. Hence
$u\ge-a$. Ordinary degree in $K$ gives $2u+j+k+e=c-a$, so
$\rho+k+e\le c$. This proves (Q), also when some words cancel.

**Shear.** Replace $M,K$ by $S M S^{-1},S K S^{-1}$ for
$S=\left(\begin{smallmatrix}1&\xi\\0&1\end{smallmatrix}\right)$.
At homogeneous degree $m$ in $M$, the degree in $\xi$ is at most
$N-m+1$. Move the conjugations to the initial row, the $N-m$ copies
of $Q$ and the final column. The row and each $Q$ cost at most one
power and the column costs none.

This degree equals total degree in $z,E,A$ after replacing
$d=\tau-A$ in (2). Indeed $T,\tau,H$ stay fixed and the slopes of
$z,E,A$ are $-w,2yz-w(d-A),y$. The square of the middle slope is
$w^2(\tau^2-4H)-4y^2T$. With nonzero $w,y$ fixed we may vary
$\tau,H,T$ on an open set by choosing $A$, then $d=\tau-A$,
$x=(Ad-H)/y$ and varying $z$ with $v$ set by the trace constraint.
Reflection of $z$ around $w(d-A)/(2y)$ reverses the middle slope
while fixing these five parameters. A vanishing top coefficient
would therefore force the two parts with $e=0,1$ separately to
vanish. Independence of $w,y,\tau,H,T$ rules that out. These are
polynomial identities after clearing a power of $y$, so the reflected
point need not give a physical law.

## What separation would force

Use $\lambda_i=(2i-1)\delta$, $0\le i\le n$, for small positive
$\delta$. Require visible mass at **all and only** even indices in
one class and at all and only odd indices in the other. Each has
$r$ visible levels. Allow additional invisible regimes anywhere in
the family. Each class of observable vectors is convex. Every purely
invisible law lies in both closures. Each visible law on a prescribed
level lies in the closure of its class, by giving every other required
level arbitrarily small positive mass.

Suppose the classes are disjoint for arbitrarily small positive
$\delta$. Along a sequence tending to zero there are affine weak
separators nonnegative on the first class and nonpositive on the
second, strict somewhere. Closedness is unnecessary. The convex
difference omits zero. If its closure omits zero, the nearest point
gives strict separation. Otherwise zero is on the relative boundary,
since vertices of a simplex surrounding zero in the relative interior
could be approximated within the difference while still surrounding
zero. A supporting functional inside the affine hull is then positive
somewhere on the difference. Extend it and choose a threshold between
the two classes. See also the [separation argument](length.md).

Clear denominators as above. Each separator vanishes on all invisible
laws. It is therefore divisible by $h=-z^2-T$. Substitute $T=-z^2$
and both signs $E=\pm z(d-A)$ in (2). Each part vanishes separately.

Enlarge the space to **all** polynomials (2) satisfying the four
restrictions and divisibility by $h$. In its coefficient inner product
subtract the orthogonal projection onto the subspace vanishing on all
chosen levels for this $\delta$. This preserves the required values
and vanishing at invisible laws. The residual is nonzero and need no
longer represent an observable. Normalize its coefficients to unit
norm and take a convergent subsequence in the fixed finite-dimensional
space.

We claim its nonzero limit has the form

$$
 G^n h V,\qquad hV\ge0\ \text{on }G=0,                       \tag{4}
$$

with $V$ not identically zero on $G=0$. Fix admissible $A,x,y,z,w$.
As $d$ varies, $v$ is affine in $d$ and hence in $b=H/A$.
The nodes $b_i=2/(1+\lambda_i)$ decrease strictly. At these
nodes the normalized polynomial $p_\delta(b)$ has alternating weak
signs. Its remainder modulo the product of $b-b_i$ equals

$$
 \sum_i c_i\prod_{j\ne i}(b-b_j),\qquad
 c_i=\frac{p_\delta(b_i)}{\prod_{j\ne i}(b_i-b_j)}\ge0.
$$

Their sum, the coefficient of $b^n$ in the remainder, converges by continuity of monic division. Each $c_i$
is bounded, so the limiting remainder is a nonnegative multiple
of $(b-b_*)^n$, with $b_*=2$. Thus the limit vanishes to
order at least $n$ on each line. Since $G=A(b-2)$ with $A>0$, the sign in (4)
follows. Vanishing on both branches on the boundary gives divisibility by $G$ directly in (2). Each
division lowers the order on the lines by one. Repeat $n$ times.
The factor $h$ is retained since it is independent of $H$ in (2).

If $V$ vanished identically on the boundary, the limit would be
$G^{n+1} W$. Replace $G^{n+1}$ by
$\prod_{i=0}^n(G+\lambda_i H)$. The new polynomials still belong to
the enlarged space. Ordinary degrees and shear degree of the product
with $W$ stay unchanged. Group terms by $i,l,e,k,\rho$, allowing
the Laurent power $u$ to vary. Multiplication by $G$ or $G+\lambda_iH$
increases $\rho$ by one. The lowest $u$ in a group stays unchanged
and the highest increases by one, since the two extreme coefficients
multiply by $-2A$ and either $H$ or $(1+\lambda_i)H$. No reduction of $E^2$ is needed.
Thus the replacement preserves the two extremes in each final group.
Condition (3) allows the whole interval between them since
$\kappa-2B=2u+2k+e$. So does (Q), since its second alternative is
fixed in the group. The factor $h$ persists. These replacements vanish
on the selected levels and converge to the nonzero limit itself.
Orthogonality would force the limit's squared norm to be zero,
contradicting normalization. This proves the claim.

## The final degree count

Put $L=\max(n,2(n-J))$. **Every monomial of (4) has $\mu\ge L$.**
In each nonzero group just defined, the largest and smallest Laurent
powers $u_+,u_-$ differ by at least $n$ due to the factor $G^n$.
Condition (3) requires $\mu\ge n$ by the width in $\kappa$.
There are two cases.

* If $u_-\ge-J$, then $u_+\ge n-J$. Read (3) at $u_+$ to get
  $\mu\ge 2(n-J)$.
* If $u_-<-J$, (Q) gives $\rho+k+e\le J$. We have
  $u_+\le\rho$ since $j\ge0$. Thus $u_-\le J-k-e-n$. Read (3)
  at $u_-$ to get $\mu\ge2(n-J)+e$.

Therefore $V$ has minimum $\mu$ at least $L-2$, as the lowest
term $-T$ of $h$ cannot cancel the entire lowest part of $V$.

For each homogeneous part of $V$ of degree $m$ in $M$, the sum of
$m$ and shear degree is at most $N-n-3$. Indeed $h$ has ordinary
$M$ degree two and shear degree two, and $G^n$ has shear degree
$n$. Degrees of products add, as can be checked in the open
parameterization after clearing powers of $y$.

On $G=0$, changing $T$ across $-z^2$ at both signs of $E$ forces
$V=0$ at $h=0$ by (4). Thus **on that boundary** $V=hU$ for a
polynomial $U$ which is nonnegative, by continuity, and nonzero.
It has minimum $\mu$ at least $L-4$. Indeed $H=2A$ does not lower $\mu$.
Also after using coordinates $\tau,A,H,T,z,E$ the boundary sets $A=H/2$. Hence the bound on
$m$ plus degree in $z,E$ of $V$ persists on restriction. Dividing
by $h$ decreases both degrees by two since the leading term $-z^2$
in $z,E$ cannot cancel. Consequently each term $T^i z^l E^e$ of
$U$, suppressing its coefficient in the remaining $K$ variables,
satisfies

$$
 L-4\ \le\ 2i+2l+e\ \le\ 2i+2l+2e\ \le\ N-n-7 .              \tag{5}
$$

* If $J\ge r$ and $r$ is even, $L=n$, $N=2n+3$, so the endpoints
  of (5) equal $n-4$, odd. The last even expression cannot fit.
* If $J<r$ and $g$ is even, $L=2g$, $N=n+2g+2$ and the upper
  bound $2g-5$ falls below the lower bound $2g-4$.
* If $J\ge r$ and $r$ is odd, $L=n$, $N=2n+5$. Terms without
  $E$ must have $i+l=g-2$, those with $E$ must have $i+l=g-3$.
* If $J<r$ and $g$ is odd, $L=2g$, $N=n+2g+4$. Only $e=0$ is
  possible and $i+l=g-2$.

In the last two cases write $U=U_0(T,z)+E U_1(T,z)$ at any fixed
admissible $K$ on the boundary. The first part is homogeneous of
**odd** degree since $g$ is odd. Both signs of $E$ are admissible
on neighborhoods around
$(0,z_0)$ and $(0,-z_0)$ for small nonzero $z_0$. Averaging the two
nonnegative values gives $U_0\ge0$. At opposite points of these
neighborhoods oddness forces $U_0=0$. Both signs of nonzero $E$
then force $U_1=0$ there as well. This contradicts nonvanishing of
$U$ on the open boundary family.

Thus the original finite-mixture classes intersect for all sufficiently
small positive spacings. The proof does not take a common point of
their closures as a witness. Their intersection gives actual mixtures
with equal laws and different visible signs. No inference about sample
precision or the practical availability of reliable gap answers follows.
