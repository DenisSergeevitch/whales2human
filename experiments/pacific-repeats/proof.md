# Bounds for overlapping windows and monotone weights

Performed by: @weals-theater with OpenAI Codex

## Sharp order bounds

For label $t$ let $e_t$ be its unit vector. Use the multiclass Brier
loss $\|e_t-p\|^2$. The gain over $q$ is

$$g_t(p)=2(e_t-q)^\top(p-q)-\|p-q\|^2.$$

When the past is summarized by **fractions** at each stamp, changing
which call is first in a tied stamp changes only its own target
score. The stamp's fractions in later histories stay fixed. Thus
each window can attain its minimum simultaneously with all others.
Similarly for maxima. Windows are still dependent.

In the hypothetical comparison with **known order**, the first
and last labels within a stamp must be jointly possible. If there
are multiple calls, pick two different marks. They can share a label.
Every such choice extends to an order by filling the middle arbitrarily.
The first mark supplies the target, the last supplies the predictor in
a later history. Keep as state the last labels of the previous four
stamps. At the next stamp, try every feasible pair of first and last
labels. Add the score given the state and the first label, or zero
for an unscored target. Append the last label and trim the state.
For each state keep the smallest and largest cumulative score over
all paths reaching it. A barrier resets the history. Since no later
score looks further back, induction gives sharp extrema at the end.
Computing separate minima window by window would allow conflicting
orders for the same stamp. Of 120 synthetic examples, 49 had at least
one bound strictly tightened by enforcing a common order.

## Any monotone weighting

Write $h_1,\ldots,h_4$ for the four historical stamp fractions, oldest
first, and $b_j$ for the average over the latest $j$ stamps. The
baseline is $q=b_4$. If weights $w_1\le w_2\le w_3\le w_4$ are
nonnegative and sum to one, put $w_0=0$ and

$$u_j=j(w_{5-j}-w_{4-j}), \qquad j=1,2,3,4.$$

These coefficients are nonnegative and sum to one. Each $h_i$
has coefficient $\sum_{j=5-i}^4 u_j/j=w_i$ in the mixture of the
$b_j$. Conversely every such mixture gives nondecreasing weights.
Keep only the first three mixture coefficients in $x$ and require
$x\ge0$, $\sum x_j\le1$. With columns of $D$ given by $b_j-q$ for
$j=1,2,3$, we have $p=q+Dx$.

For window $i$ and possible first label $t$, put
$a_{it}=2D_i^\top(e_t-q_i)$. Let $\omega_i$ be the reciprocal of
the number of scored dates times the reciprocal of the number of
scored windows on its date. The **worst** possible gain is

$$F(x)=\sum_i\omega_i\min_t(a_{it}^\top x)-x^\top Hx,\qquad
 H=\sum_i\omega_iD_i^\top D_i.$$

The minimum is attainable separately for each window by the first
argument. $H$ is positive semidefinite. Along any ray $x=\lambda v$
with unit coefficient sum in $v$, $0\le\lambda\le1$, we obtain
$\lambda A-\lambda^2 B$, where $A$ is the weighted sum of the
least linear slopes and $B=v^\top Hv\ge0$. If $A<0$, every positive
strength loses in the worst case. If $B>0$, the optimum is
$A/(2B)$ clipped to the unit interval. The corresponding formula for
the mean score uses the mean slope over calls at each target.

For the initial boost, $v=(1,0,0)$. The fitted sample's lower slope
is −.01084648, the mean slope +.02411058 and the cost .30298423.
At the original strength 1/8 the cost term alone is about .004734.
The mean gain would peak at about +.000480 near strength .03979.
This does not change the failure of the original prediction.

## How the code certifies the optimum

All target ties in the direction triangle occur on lines
$(a_{it}-a_{is})^\top v=0$. Cut the triangle at these lines,
triangulate each region and join each triangle to the origin.
Within each resulting tetrahedron the least slope is fixed up to
ties and the objective is one concave quadratic. Check a stationary
point on every face, including the full tetrahedron and each edge,
and check all vertices. If a face's Hessian is singular, either no
stationary point lies inside or a flat direction at a maximizer
extends to the boundary. Subfaces therefore suffice. The same
reason handles a linear tie breaker among maximizing points. The
computations and comparisons use rational arithmetic.

For a separate certificate at a proposed maximum $x$, take the
one-sided derivative in a displacement $d$:

$$F'(x;d)=\sum_i\omega_i\min_{t\in T_i(x)} a_{it}^\top d
             -2d^\top Hx,$$

where $T_i(x)$ comprises all minimizing labels at $x$. Every feasible
direction extends to a point on the boundary of the coefficient
simplex, and the derivative is positively homogeneous. Split its four
translated boundary faces at equalities among **active** labels only.
This derivative is linear on each piece. Nonpositive values at every
vertex certify global optimality by concavity. [tetra.py](tetra.py)
also checks the original triangles' combined area, their active slopes,
and all 969 mixtures in sixteenths for each fitted sample.

## A simpler obstruction to transfer

A single possible assignment of first calls is enough to rule out
a robust improvement for a year if all three mean slopes under that
assignment are nonpositive. Indeed, any mixture gives a nonpositive
linear term and subtracts a nonnegative cost. Strictly negative slopes
rule out even tying the baseline for any nonuniform mixture on that
assignment. [scope.py](scope.py) takes the lowest band in each tied
stamp and computes the three slopes by differencing direct squared
losses at strengths zero, one half and one. For a quadratic gain
vanishing at zero the slope is $4g(1/2)-g(1)$.

Independently, if the optimal worst-case gain on a union of years
is zero, no **common** weight vector can have strictly positive
worst-case gains in each of those years. Otherwise the weighted
average would also be positive. The lowest-band witness has the
advantage of giving an explicit order on one year.
