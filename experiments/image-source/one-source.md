# One stationary emitter can generate two or three moving lags

**Claim.** For $k=2$ or $3$, take any $k$ bounded curves $L_p(m)$
of arrival difference B minus A against mean arrival time. Assume they
are Lipschitz with constant $r<2$ in equal time units. A finite set of
assigned points suffices. Join points linearly, extend by constants
and discard identical repeats within each path when drawing its curve.
The following construction realizes all the assigned arrival pairs
using one stationary source, two moving receivers, and one or two fixed
plane reflectors. Only the assigned rays need to be retained.

This is a timing counterexample. It assumes homogeneous propagation at
constant speed $c$, free receiver trajectories, free range, and
arbitrary omissions even of direct arrivals. The emitter need not carry
either receiver. No acceleration or amplitude constraint is imposed.

## Construct the rays

Use one physical time axis. An unknown constant offset $b$ on B can
be subtracted by replacing $(m,L)$ with $(m-b/2,L-b)$. Centering
the observed lag range minimizes the bound $M\ge\max|L_p|$. Choose
$M>0$, $J>4kM$, $H_1=0$, and $H_p>M$ for $p>1$.
Set $J_p=J+H_p$ and $S_p=cJ_p e_p$ along orthogonal coordinate axes
in $k$ dimensions. Embed the two-dimensional case in three dimensions.
Place the source at $S_1$ and each mirror on the perpendicular
bisector of $S_1,S_p$. The image of the source in that mirror is
$S_p$.

For each receiver separately, let $\sigma=-1$ for A and $+1$ for B.
At **one reception time** $t$, invert each increasing onto map

$$
t=m_p(t)+\sigma L_p(m_p(t))/2.
$$

Each inverse has Lipschitz constant at most $2/(2-r)$. Choose one
position $X(t)$ for this receiver that satisfies all $k$ equations

$$
|X(t)-S_p|=cJ_p+y_p(t),\qquad y_p(t)=c\sigma L_p(m_p(t))/2.
$$

The reflected distances exceed the direct distance by at least
$c(H_p-M)>0$. The receiver lies on the source side of every mirror.
For any other mirror $q\ne p,1$, the image $S_p$ is also on its
source side since $|S_p-S_1|^2<|S_p-S_q|^2$. Thus the straight segment
from the receiver to $S_p$ meets its own mirror without obstruction.
Folding there gives a valid single reflection.

For a point $(m,L_p(m))$ the two reception times are $m\pm L_p(m)/2$.
Subtracting the respective travel times gives **the same emission time**
$u=m-J_p$. Each emitted click can produce all paths. The direct
arrival precedes each reflected copy on either receiver by at least
$H_p-M$. Keeping only the assigned arrivals gives the prescribed
observations. If distinct emissions are required, coincident midpoints
within one path need separate treatment. Across paths, finitely many
values of $H_p-H_q$ can cause exact coincidences.

## Recover a single trajectory for each receiver

Let $R=c\sqrt{k}M$ and $F_p(X)=|X-S_p|-cJ_p$. On the closed ball
of radius $R$ about zero, each row of the derivative of $X+F(X)$
has norm at most $2R/(cJ)$. Indeed, replacing $X-S_p$ by $-S_p$
changes its normalized direction by at most $2|X|/|S_p|$, by the
triangle inequality. The operator norm is therefore at most
$q=2kM/J<1/2$. Start at zero and iterate

$$
X_{n+1}=X_n+F(X_n)-y.
$$

Since $F(0)=0$ and $|y|\le R/2$, this contraction maps the ball into
itself. The iterates approach its unique fixed point in the ball with
error at most $q^n R$. Subtract the fixed point equations at two
times to bound position change by $|\Delta y|/(1-q)$. Receiver speed
is thus bounded almost everywhere by

$$
\frac{c\sqrt{k}\,r}{(2-r)(1-q)}.
$$

Use rates giving a subsonic bound for a physical example. For instance,
$r=0.006$ and $J=20kM$ give speed below $0.006c$ for both values
of $k$. To guarantee distinct receivers, reflect one entire trajectory
across the affine hyperplane through the $k$ image and source points
in the construction space. It preserves every distance and the speed.
The hyperplane is at least $cJ/\sqrt{k}>R$ from zero, so the two
balls are disjoint.

## A finite check on emission spacing

For two paths write $H=H_2$. Give each series one binary variable
$x$, zero for direct and one for reflected. For clicks $i,j$ with
midpoint difference $d=m_i-m_j$, forbid each joint assignment $(a,b)$
of their series that violates either inequality

$$
a=b\implies |L_i-L_j|\le r|d|,\qquad
|d-(a-b)H|\ge g .
$$

Each forbidden assignment is a two-literal clause. For distinct labels
the spacing violation is an open interval about $d/(a-b)$ of radius
$g$. Check each endpoint and each intervening open cell separately.
If one emission may be seen on both paths, exempt exact equality of the
two emission times across different paths and also split at the center.
Within a series the label is shared even for unequal click times.

This check is exact for the fixed mean travel times above. Intersect
the closed timing solution with $H>M$ for this geometric guarantee.
Failure leaves variable mean travel times and other geometries open.
A successful fit does not estimate reflector positions, detector
losses, or the probability of a single caller.

## Synthetic replay

Run these commands from the directory containing the scripts with
Python 3.12 and the standard library.

```
python3 -IB ray_check.py
python3 -IB gap_check.py
```

The geometry test reconstructs 1,204 and 1,806 arrivals for two and
three paths. It compares the fixed point with a quadratic solution,
checks the reflection angles, and recovers the emission times within
$10^{-10}$ time units. The spacing test evaluates all cells in parallel
by bitwise transitive closure on the 2-SAT implications. It checks
1,000 small synthetic problems against exhaustive label enumeration,
including solutions confined to individual boundary points.
