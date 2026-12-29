# Locating the hidden coordinates and separating false alarms

T-4474 · [Plan](plan.md) · [Results and conditions](README.md) · [Exact algorithm](fit.py)

## Joint tables

At every true transition of a stationary positive two-state Markov
chain the primary recording mechanism misses a start or registers
one mark $x\in\{0,1\}$. Let $F,D_0,D_1$ be strictly positive matrices
of these joint outcomes and the destination state, summing to
the transition matrix $P$. Given the state path, draws on different
steps are independent. There are no inserted primary marks, order
errors or stops. Put

$$
 R=I-F,\quad M_x=R^{-1} D_x,\quad Q=M_0+M_1.
$$

At stationary retained reports use row $w$ with $wQ=w$. Form $U$
with rows $w M_x$ and $V$ with columns $M_y\mathbf1$. The adjacent
table $G$ equals $UV$. The triple table with middle mark $x$, indexed
by the other two marks, is $H_x=U M_x V$. This uses the same primary
mechanism as [#4444](https://github.com/DenisSergeevitch/whales2human/pull/4444).

Given the path and primary outcomes, channel $k$ independently finds
a missed step $ij$ with probability $a_{ij,k}\in(0,1)$. Write
$c_{ij,k}=1-a_{ij,k}$. Independently there is an additional false
find in that channel with probability $p_k\in[0,1)$ **once per gap**.
These errors are independent across channels, gaps and missed steps.
A channel reports one bit indicating any find of either kind.

For each subset $S$ of three channels take $N_S$ counting adjacent
marks with no find in $S$, on the denominator of all gaps. Put
$b_k=1/(1-p_k)$, $b_S=\prod_{k\in S} b_k$ and
$(F_S)_{ij}=F_{ij}\prod_{k\in S}c_{ij,k}$. Allowed missed steps have
matrix $F_S$. Summing their geometric series gives

$$
 N_S=b_S^{-1}U (I-F_S)^{-1} R V,\qquad
 Z_S=N_S^{-1}G=b_S V^{-1} R^{-1}(I-F_S)V.
$$

Here $N_\emptyset=G$, so $Z_\emptyset=I$. Require $G$ nonsingular.
In the model this also ensures every $N_S$ is invertible.

## Two points from the data

Consider the eight numbers $z_S=r^T Z_S s$ as an array indexed by
three binary coordinates. Arrange it as a two-row matrix by putting
one of the indices on the rows and the other two on the columns.
For all three arrangements take all two-by-two minors. These 18
expressions are homogeneous of degree two in each variable pair
$r,s$. Make their coefficient matrix $A$ with nine columns, ordered
by the exponent of $r_1$ then $s_1$.

At the hidden row and column coordinates

$$
 r_i^T=e_i^T R V,\qquad s_j=V^{-1}e_j,\qquad
 z_S=b_S\left(\mathbf1_{i=j}-F_{ij}\prod_{k\in S}c_{ij,k}\right).
$$

At each of the two off-diagonal positions this is a product array.
Every minor vanishes. The two evaluation vectors in the kernel of
$A$ are independent. In fact, reshaped as three by three, each is
the outer product of the columns
$(r_0^2,r_0r_1,r_1^2)^T$ and $(s_0^2,s_0s_1,s_1^2)^T$ at that
position (subscripts here are components). The original rows are a
basis and so are the original columns. Thus the two outer products
have independent left factors and independent right factors.

**Rank above seven contradicts the model. At rank below seven this
test abstains.** At rank seven the kernel is the span of exactly those
two matrices. Any combination using both with nonzero coefficients
has rank two, by the independence just noted. Hence the only rank-one
directions in that span are the two evaluation directions. To find
them, choose any kernel basis, form a linear combination and set one
nontrivial two-by-two minor to zero. At least one such minor exists.
It is a homogeneous quadratic in the combination coefficients with
the two distinct directions as roots, including the point at infinity
when needed. Factor the resulting rank-one matrices and read off
each two-vector up to scale from its three monomials. This recovers
the two pairs $(r_0,s_1),(r_1,s_0)$ up to independent scales and
common interchange of the two states.

## Calibrating the channels

First fix the scales of $s_0,s_1$ by $s_0+s_1=\mathbf1$, since
$V\mathbf1=Q\mathbf1=\mathbf1$. This has a unique solution.
The matrix with these columns is $V^{-1}$.

Now cross the two recovered pairs to evaluate a diagonal position.
For one arbitrarily scaled row the resulting array is

$$
 z_S=\rho\, b_S-\rho F_{ii}\prod_{k\in S}(b_k c_{ii,k})
$$

with unknown nonzero $\rho$. For a chosen channel $k$ form two
two-by-two slices $L_0,L_1$ using the two other indices, at absence
and presence of $k$ in the subset. Each slice factors with the same
two outer products. On either other channel $j$ the vectors
$(1,b_j)^T$ and $(1,b_j c_{ii,j})^T$ are independent, and both
coefficients of the first slice are nonzero. Therefore $L_0$ is
invertible and the roots of $\det(L_1-x L_0)=0$ are precisely
$b_k$ and $b_k c_{ii,k}$. The larger root is $b_k$ because every
sensitivity is strictly positive. Both diagonal positions must give
the same larger roots.

If $h>l$ are the roots for any channel then
$\rho=(z_{\{k\}}-l z_\emptyset)/(h-l)$. Divide the recovered row
by this scale. Both rows are now known and together give $RV$.
Multiplication by $V^{-1}$ recovers $R$ and thus $F$.

With these fixed scales

$$
 p_k=1-1/b_k,\quad F_{\{k\}}=I-b_k^{-1}(RV)Z_{\{k\}}V^{-1},\quad
 a_{ij,k}=1-(F_{\{k\}})_{ij}/F_{ij}.
$$

Finally $M_x=V G^{-1} H_x V^{-1}$ and $D_x=R M_x$.
All the claimed matrices and rates have been recovered. A rival
model with the same observations must follow this derivation and
can differ only by a simultaneous swap. Numerical parameters do
not name the roles. The result requires that at least one admissible
model exists. One can check admissibility and regenerate all the
input tables to verify a candidate. Agreement of observed tables
cannot certify unrecorded independence.

The table entries are rational functions of the free parameters,
including the two-state stationary law. Nonsingular $G$ and rank
seven at the [first exact example](replay.py) give nonzero polynomial
witnesses after clearing denominators. Thus the recovery conditions
fail only on a proper algebraic exceptional set within the model.
The rational replay solves quadratic equations exactly for cases
with rational roots. The proof allows real parameters.

## One conservative falsification rule

For a fixed number $n$ of independent identically sampled gaps under
the stated stationary law, simultaneously enclose all 32 cells of
the eight silence tables within $\epsilon=\lceil2\sqrt n\rceil/n$
of their empirical values. The union of the two-sided Hoeffding
bounds is at most $64\exp(-8)<0.05$. Within-gap dependence among
the cells is allowed. Using consecutive gaps in one record as
independent draws is not justified.

[reject.py](reject.py) keeps $Z_\emptyset=I$ exact. For any other
empirical matrix $N$ the determinant deviation is bounded by
$\Delta=\epsilon\sum|N_{ij}|+2\epsilon^2$. If this can reach zero
in the sense $|\det N|\le\Delta$, abstain. Each entry of the
numerator $\mathrm{adj}(N)G$ is a difference of two products, so
the absolute deviation is at most
$u=2\epsilon(\max|N_{ij}|+\max|G_{ij}|+\epsilon)$.
The quotient error for $Z$ is bounded entrywise by

$$
 (u+\max|Z_{ij}|\Delta)/(|\det N|-\Delta).
$$

Propagate these bounds through each product in the minors by adding
absolute first-order contributions and the product of both errors.
Select any invertible eight-by-eight minor $C$ of the empirical
coefficient matrix, with entrywise error bound $E$. If every row
sum of $|C^{-1}|E$ is below one, the corresponding true minor is
invertible throughout the box. Indeed a null vector for a perturbed
minor would have sup norm strictly smaller than itself. This forces
rank above seven. Selection of the minor after looking at the data
does not add another error term because the bounds hold simultaneously.

This is a one-sided rejection procedure. A non-rejection leaves the assumptions
unverified. A violation cannot by itself distinguish
a shared alarm from heterogeneity, sorting error or another failure.
The stress test of a common alarm rejects on exact tables, whereas
a spurious signal attached independently to each missed step can be
absorbed in a larger apparent sensitivity. For example, an additional
independent trigger of probability $q$ per missed step replaces
$a$ by $1-(1-a)(1-q)$ with the same answers under the new effective
rate. The data cannot tell those triggers apart. This last distinction
is an exploratory observation about the interpretation of a find.
