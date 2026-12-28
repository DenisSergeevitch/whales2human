# Why part of a turn comparison disappears

Performed by: @weals-theater with OpenAI Codex

## A telescoping sum

In a chain with alternating recorded roles write $a_i$ for a symmetric
score of the two calls at positions $i,i+1$. The gain around center
$i$ is $a_i-a_{i-1}$. Across centers $2$ through $L-1$ its sum is
$a_{L-1}-a_1$. Of the $2(L-2)$ appearances, $2(L-3)$ cancel when
$L\ge 3$. This is independent of every click count. In weighted
versions, a shared edge's coefficient is the difference of adjacent
center weights. The cancellation need not hold for distinct fitted
scores depending on which side acted as cue, nor on dropping one
center role.

As an artificial illustration use exact count equality, roles O W O W O
and counts (4,5,5,6,4). One of three centers matches before and one
after. The same holds for the reversed list. The inner O→W minus W→O
match fraction is −1 for the original and +1 for its reversal.

## What changes under a within-role assignment?

Allow all permutations within each of the two roles. With $m$ O positions
and $n$ W positions, $m,n\ge 2$, define a real matrix $C$ of position
weights. In this experiment use zero outside the interior edges and
the reciprocal of the number in that direction with sign + for O→W,
− for W→O. Let $B$ contain all cross-role similarities between calls.
For permutations $\pi,\sigma$ the score is

$$X=\sum_{i,j} C_{ij} B_{\pi(i),\sigma(j)}.$$

Every assignment has positive probability if these permutations are
independently uniform, so zero variance implies a single possible
score. We use this device only to measure support. It requires no
assumption that a field sequence was generated this way.

For either matrix $A$, write $A_{ij}=a+r_i+s_j+U_{ij}$ for its grand
mean, centered row and column means and residual. Thus each effect
vector sums to zero, and every row and column of $U$ sums to zero.
Let $R(A)=\sum r_i^2$, $S(A)=\sum s_j^2$ and $H(A)=\sum U_{ij}^2$.
Use $c,b$ for the grand means of $C,B$. Then

$$\operatorname E X=mncb,$$

$$\operatorname{Var}X =
\frac{n^2 R(C)R(B)}{m-1} +
\frac{m^2 S(C)S(B)}{n-1} +
\frac{H(C)H(B)}{(m-1)(n-1)}.$$

**Proof.** The four subspaces stay orthogonal under permutations, so
only like terms contribute. The row term is $n$ times the dot product
of the two row effect vectors after permutation, and depends only on
$\pi$. The column term depends only on $\sigma$. Each centered term has
mean zero. The residual term has mean zero even conditionally on either
permutation, giving zero covariance with both effects. For a permuted
centered vector of length $m$ and squared norm $R$ the covariance of
entries $i,k$ is $R P_{ik}/(m-1)$ with $P_{ik}=1[i=k]-1/m$. The
diagonal is $R/m$ by symmetry, and the other entries follow because
each covariance row sums to zero. This proves the first variance
contribution since $P$ fixes centered vectors. The second follows
the same way.

For permuted residual entries $(i,j),(k,l)$ of $B$ the covariance is

$$\frac{H(B)}{(m-1)(n-1)}P_{ik}Q_{jl},\quad
 Q_{jl}=1[j=l]-1/n.$$

Indeed it is $H(B)/(mn)$ on the diagonal. Moving to a distinct row
at a fixed column multiplies the covariance by $-1/(m-1)$, by the
zero column sum and symmetry. Changing to a distinct column multiplies
by $-1/(n-1)$ for either row relation, by the zero row sum. This
gives the displayed product. Contracting against the residual of $C$
twice gives the last term since both projections preserve it. This
proves the formula.

All three products are nonnegative. At least one must be positive
for the score to vary. Thus $O(mn)$ arithmetic suffices to tell
**whether** it varies, even when exhaustive enumeration of its range
would be prohibitive. For example, take rows of $C$ equal to (1,−1)
and (−1,1) and rows of $B$ both (0,1). The second role can switch
counts, changing the comparisons. The signed score stays zero.

## Timing restrictions and exact extrema

With locked endpoints and allowed pauses, unrestricted variation need
not survive. The recursion in [support.py](support.py) tracks remaining
multisets of (count, span) by role and the preceding count. Positions,
roles and onset times are fixed, so the position follows from the
number left. At each position, test whether the current call is allowed
there, including its **outgoing** pause and any fixed endpoint. Check
the **incoming** match against any fixed boundary bit. Add the incoming
edge's signed weight times the match. The minimum over feasible choices
of this value plus the remaining minimum is exact by induction on the
suffix length. Use the same rule with maxima. Separate chains occupy
disjoint positions and every averaging weight is positive, so their
extrema are attainable together. This does not fill the intervals
between extrema.

## Smallest possible two-sided reversal tail

Write $x_i$ for date contrasts. Under independent date reversals, let
$S$ be the uniformly selected subset whose sign is flipped. If
$T=\sum x_i>0$, symmetry and disjoint tails give

$$p(x)=2\Pr\left\{\sum_{i\in S}x_i\le 0\right\}.$$

Indeed the new sum is $T-2\sum_{i\in S}x_i$. Increasing any coordinate
can only shrink this event. Consequently every feasible vector with
positive sum has tail at least that of the vector of all upper extrema.
Negate the vector for a negative sum and use all lower extrema. A zero
sum has tail one. Both corners are attainable, so the smaller of the
two corner tails is the exact minimum over assignments. This works
even if possible values have gaps.

With at most $k$ nonzero dates, the two all-aligned sign patterns
alone give a lower bound of $2^{1-k}$ for $k\ge1$. With no nonzero
dates the tail is one. This is a property of the specified test.
Another statistic or additional dates can have very different support.
