# Fixed-ray conflicts with speed and curvature

Part of the [plan](plan.md). Use seconds in the formulas, including
the timing radius µ. Let a,b be true arrival times on the common
clock and X,Y the nominal times. Write m=(a+b)/2 and f(m)=b−a.
For an observed pair put t=(X+Y)/2 and y=Y−X.

## Eliminating the two asynchronous clocks

For tag i let rᵢ be the slant range to its stationary source and
$h_i(s)=s-r_i(s)/C$. These functions send reception time to emission
time. The matching requires $h_A(a)=h_B(b)$. Their derivatives
$u=h_A'(a)$ and $w=h_B'(b)$ lie in $[1-v,1+v]$, with $v=V/C$.
Thus the two clocks are invertible. Along the common emission
interval, midpoint is strictly increasing and

$$
a'=\frac{2w}{u+w},\qquad b'=\frac{2u}{u+w},\qquad
f'=\frac{2(u-w)}{u+w},\qquad |f'|\le L=2v .
$$

The speed bound also follows without differentiability. For any two
emissions the true arrival increments have the same sign on both
clocks and their difference is bounded by v times the sum of their
magnitudes. Every B−A increment is therefore bounded by L times the
midpoint increment in magnitude.

For the curvature case let $R=500$ m. A receiver trajectory x
relative to the fixed source has unit direction $e=x/\|x\|$.

$$
r''=e\cdot x''+\frac{\|x'\|^2-(e\cdot x')^2}{r},
\qquad -A\le r''\le A+V^2/R.
$$

Put $J=V^2/R$. On differentiating again,

$$
f''=\frac{8(w^2 h_A''-u^2 h_B'')}{(u+w)^3}.
$$

The asymmetry of the range bounds matters. For a positive numerator
use $h_A''\le A/C$ and $-h_B''\le(A+J)/C$. For the other sign
interchange the two tags. For positive u,w the function
$((A+J)u^2+A w^2)/(u+w)^3$ decreases in each variable here.
The u derivative has numerator
$(A+J)(2uw-u^2)-3A w^2\le(J-2A)w^2\le0$ after removing a
positive denominator. The w derivative has numerator
$A(2uw-w^2)-3(A+J)u^2\le0$. Both chosen budgets satisfy $J\le2A$.
Evaluate at $u=w=1-v$ to obtain

$$
|f''|\le K=\frac{2A+V^2/R}{C-V}.
$$

This uses the range floor on the entire time interval. A value
only at the selected points would be insufficient.

## Timing errors

Extend f linearly using its endpoint derivatives when a nominal
midpoint falls just outside the true interval. This preserves the
speed and derivative Lipschitz bounds. A constant extension suffices
for speed alone. A lone midpoint needs no derivative claim.
For clock corrections $e_A,e_B$ of magnitude at most µ,

$$
|f(t)-y|\le |e_B-e_A|+v|e_A+e_B|\le2\mu.
$$

This also accommodates ties and uncertain order. Only the nominal
midpoints need sorting. A common lag function through these vertical
boxes is necessary for all retained fixed-ray pairs.

## Pair and triple exclusions

For each unordered pair, make a conflict exactly when

$$
|y_j-y_i|>4\mu+L|t_j-t_i|.
$$

The excess is the left side minus the right side. For speed alone,
pairwise compatibility suffices for a scalar Lipschitz lag through the
boxes, by taking the minimum of their upper cones. There may still
be other constraints on a physical trajectory.

For each triple with $t_i<t_j<t_k$ put $h=t_j-t_i$ and
$g=t_k-t_j$. Test the chord residual

$$
\left|y_j-\frac{g y_i+h y_k}{h+g}\right|>4\mu+
\frac{hg}{h+g}\,Q(h+g).
$$

Here, for $s>0$,

$$
Q(s)=\int_0^1\min(K s z,2L)\,dz=
\begin{cases}
K s/2 & K s\le2L,\\
2L-2L^2/(K s) & K s>2L.
\end{cases}
$$

To see the inequality compare the two true secants as averages of
the derivatives at $t_j-hz$ and $t_j+gz$. Their difference in
magnitude is bounded by Q. Multiply by $hg/(h+g)$ to get deviation
from the chord. The observation errors contribute at most $4\mu$,
since the outer coefficients are nonnegative and sum to one.
This combines both budgets on long spans and reduces to the usual
$K h g/2$ curvature allowance on short ones. Again use the positive
left-minus-right excess. Include all strictly ordered triples for
the counts. Discard any hyperedge containing a smaller conflict before
searching. Equal midpoints still receive the pair test.

## Verifiable deletion bounds

For each assignment of speed and tolerance, and at each deletion
unit, solve the pair family alone and its union with all bad triples.
A valid hitting set is an upper bound on the number needed to remove
these necessary conflicts. Lower certificates can use disjoint
hyperedges, nonnegative rational edge weights with total at each
vertex at most one, or complete branching. A branch on an edge
must consider deletion of each of its vertices. A feasible deletion
example must actually hit every edge. Check single-vertex conflicts
after collapsing by series. Use a lexicographically first minimum
solution if several exist. A vertex is mandatory for minimum cost d
when keeping it rules out every solution of size d. It is possible
when some size-d solution deletes it. A deterministic disjoint family
can be found greedily, shortest edges first then lexicographic order.
It need not have maximum size.

## Optional common-curve strengthening

Keep a knot at every distinct nominal midpoint, including removed
observations. Use lag variable F and derivative G per knot. Require
$|G|\le L$ and impose $|F-y|\le2\mu$ only for retained observations.
Across neighboring knots at distance h require

$$
|\Delta F|\le Lh,\quad |\Delta G|\le Kh,
$$

$$
|\Delta F-h(q G_i+(1-q)G_{i+1})|
\le Kh^2(q^2+(1-q)^2)/2
$$

for $q\in\{0,1/4,1/2,3/4,1\}$. This follows by integrating the
endpoint derivative bounds on the two subintervals split at q.
Retain all pair and triple exclusions. If an infeasible subset is
found by linear programming, certify it by a nonnegative rational
combination of its inequalities. A finite bound
$|F|\le\max|y|+2\mu+L(t_{max}-t_{min})$ is valid whenever a
mark is retained. Bound any residual dual coefficients using these
finite variable limits. A strict contradiction supplies another
hyperedge on the observed marks used in that certificate. Resolve
the enlarged hitting problem. Even a feasible knot assignment need
not correspond to a physically realizable receiver path.
