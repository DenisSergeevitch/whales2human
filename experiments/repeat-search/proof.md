# What two repeated-search tables add

T-4547 · @weals-theater with OpenAI Codex

[Design](plan.md) · [Code](recover.py) · [Checks](check.txt) ·
[Indistinguishable models](witness.py)

## What the reviewer sees

Use two true roles. Joint matrices F, D₀, D₁ give the next role
and either a miss or primary mark x, conditional on the current role.
All entries are positive. P = F+D₀+D₁ is row stochastic. Given the
path, primary outcomes are conditionally independent. Work at
stationary retained events. There are no reordered or inserted
primary marks. Set

~~~text
R = I−F,     Mₓ = R⁻¹ Dₓ,     Q = M₀+M₁,     wQ = w,   w1 = 1.
~~~

Let U have rows wMₓ and V columns Mₓ1. The primary pair and triple
tables are G=UV and Hₓ=UMₓV, retaining the middle primary mark x.

In procedure k (A or B), a pass independently finds each naturally
missed start with probability aₖ(ij) on true transition ij. For an
artificially hidden mark use a separate probability dₖ(ij). Neither
depends further on the recorded label. All sensitivities are in
(0,1). Each pass also has one independent false alarm of probability
pₖ in [0,1), even on an interval with several hidden marks. A find
or alarm sets that pass's flag. Passes are independent conditional
on the path and primary outcomes. In particular AA uses two fresh
passes. Write

~~~text
bₖ = 1/(1−pₖ),      eₖ = bₖ(1−aₖ),      uₖ = bₖ(1−dₖ).
~~~

For a multiset S of passes let b_S, e_S and u_S be the products
over S, entry by entry for arrays, including multiplicities and
using ones for empty products. Use ⊙ for entrywise multiplication.
Let N_S be joint endpoint probabilities for an ordinary gap and
all passes in S reporting no find. Y_Sₓ is the analogous table for
an enlarged interval with **one** hidden primary mark x. Divide
by all assignments in each arm. Sum over runs of natural misses:

~~~text
K_S = b_S I − F ⊙ e_S,         J_Sₓ = Dₓ ⊙ u_S,
N_S = U K_S⁻¹ R V,             Y_Sₓ = U K_S⁻¹ J_Sₓ K_S⁻¹ R V.
~~~

The inverse series converges since every row sum of F is below
one. The alarm factor appears once per search per interval. For
each extra hidden mark, J adds a b_S that cancels the b_S in one
more inverse. For the empty S we recover G,Hₓ.

## Recover the axes from one-pass arms

Keep all four single-pass arms, as in
[#4506](https://github.com/DenisSergeevitch/whales2human/pull/4506).
Two procedures, each on ordinary and enlarged intervals.
Now the scaled failure on a hidden mark can differ freely from that
on a natural miss. With G invertible so are U,V and every N_S.

~~~text
E₀ₓ = G⁻¹Hₓ                   = (RV)⁻¹ Dₓ V,
Eₖₓ = Nₖ⁻¹ Yₖₓ Nₖ⁻¹ G        = (RV)⁻¹ (Dₓ ⊙ uₖ) V,
Z_S = N_S⁻¹ G                 = (RV)⁻¹ K_S V.
~~~

Here 0 in the first subscript means unweighted primary probabilities.
The E terms see the planted failures uₖ. The Z terms see natural
failures eₖ. The cancellation uses no equality between them.

For each row r of RV and column s of V⁻¹ the 3 by 2 array rEₖₓs
has rank one. Both columns have the same multipliers (1,u_A,u_B)
at that true transition. Use the two-plane test in the independent
check of #4506. Write each of its three minors as y(r)ᵀ C y(s),
with y(v) = (v₀²,v₀v₁,v₁²)ᵀ. In [the code](recover.py) the
coefficient of r₁ to power i and s₁ to power j, taking first
coordinates one, is Cᵢⱼ.

The two physical y(r) span a plane, as do the two y(s). Each
C sends the latter into the one-dimensional orthogonal complement
of the former. If C has rank two its right null line must lie
in the column plane. Its left null line lies in the row plane.
Require two independent null lines on each side, determining each
plane, and two distinct real intersections with (1,t,t²). These
are all possible directions, since RV has strictly positive
columns Dₓ1 and an invertible positive 2 by 2 V has no zero
entries in its inverse. The replay uses exact rational roots.

Normalize both rows of the resulting T to start with one. Scale
the recovered columns into W with W1=1, since V1=1. Require
the diagonals of L=TW to be positive and the off-diagonals
negative. This selects one column order for the chosen row order.
Any compatible model has W=V⁻¹ and RV=diag(h)T for some positive
row scales hᵢ. The remaining common role swap does not affect the
targets. In particular R=diag(h)L.

## The diagonal comparison

On row i write f=Fᵢᵢ and suppress i in scalar quantities.
Normalize each observable Z by the same diagonal entry:

~~~text
m_S = (T Z_S W)ᵢᵢ / Lᵢᵢ = (b_S − f e_S(ii))/(1−f).
~~~

For k,l in A,B, allowing k=l, define
cₖ = bₖ−eₖ(ii) = bₖaₖ(ii) > 0. Then

~~~text
mₖ − bₖ = f cₖ/(1−f),
Dₖₗ = mₖ mₗ − mₖₗ = f cₖ cₗ/(1−f)².
~~~

Here Dₖₗ denotes a scalar difference, distinct from the mark
matrices D₀,D₁. These identities use independent detection and
alarms on the **same** underlying gap. Require positive Dₖₗ.
Two types of pairs give the positive ratio ρᵢ = c_A/c_B.

| Paired ordinary arms | ρᵢ |
|---|---|
| AA, AB | D_AA / D_AB |
| AB, BB | D_AB / D_BB |
| AA, BB | √(D_AA / D_BB) |

Each row supplies one line in the two alarm reciprocals,

~~~text
b_A − ρᵢ b_B = m_A − ρᵢ m_B.
~~~

Require distinct ratios across rows. Intersect the lines. For
either supplied pair,

~~~text
f = (mₖ−bₖ)(mₗ−bₗ)/Dₖₗ,       hᵢ = (1−f)/Lᵢᵢ.
~~~

This recovers R and F. Left multiplication by diag(h)T and right
multiplication by W turn E₀ₓ,Eₖₓ,Zₖ respectively into Dₓ,
Dₓ ⊙ uₖ and bₖ I−F ⊙ eₖ. Divide entrywise to recover the two
failure arrays. Recover pₖ, aₖ, dₖ and P. Require valid probabilities
and an exact match on every input including both hidden labels
and all answers. These conditions are sufficient, so failure to
recover is inconclusive. A third pair type, if held back, must
agree with the resulting prediction under the model. Agreement
does not validate conditional independence.

## Why one pair type is insufficient even with more hidden labels

Here is a construction preserving a single supplied pair kl, along
with both single procedures. Start with valid parameters. Choose
nearby b′_A,b′_B. For each diagonal let

~~~text
f′ = (mₖ−b′ₖ)(mₗ−b′ₗ)/Dₖₗ,      gᵢ = (1−f′)/(1−f).
~~~

Multiply rows of R and both Dₓ by gᵢ. Put F′=I−R′, keep every u
fixed, and keep e on off-diagonal entries fixed. For procedure t
on diagonal i put

~~~text
e′ₜ(ii) = [ b′ₜ − (1−f′)mₜ ] / f′.
~~~

Use these scaled failures and new b values to define sensitivities.
These choices preserve both mₜ and by construction also mₖₗ.
Thus for each allowed subset S,

~~~text
K′_S = diag(g) K_S,         J′_Sₓ = diag(g) J_Sₓ.
~~~

Check the diagonal via m and the off-diagonals by row scaling.
In particular the empty subset preserves all Mₓ. For an interval
hiding an arbitrary sequence x₁,…,xᵣ and ending in y the silence
operator is

~~~text
(K_S⁻¹ J_Sx₁) … (K_S⁻¹ J_Sxᵣ) K_S⁻¹ Dᵧ.
~~~

It is unchanged. Inclusion-exclusion over subsets of quiet passes
gives every exact answer pattern. Products give the same law along
disjoint interiors, including adjacent intervals sharing a boundary.
The stationary initial retained law is the same. Conditioning on
primary marks and previously observed answers therefore also gives
the same law under adaptive assignment using just those marks,
answers and independent randomness. The result does not cover
revisiting a hidden start in another overlapping window.

At an interior model with determinant zero, increasing one b used
in the pair decreases both f′ values and increases both row scales.
Decreasing it does the reverse. The new determinant is
1−g₀P₀₁−g₁P₁₀. All probabilities stay valid for small enough
perturbations by strict positivity, proving the possible sign
change. [Exact witnesses](witness.txt) also start from models
with nonzero sign and exact transfer. Each has an equivalent
opposite-sign model violating transfer under the specified menu.

The distinct-ratio condition matters. When both ratios equal ρ,
choose shifts with Δb_A=ρ Δb_B. Then (mₖ−b′ₖ)/(mₖ−bₖ) is
the same for both k on each diagonal, so the new f′ preserves
**all three** pair types. Neither a large sample nor deeper
hiding forces a unique sign in that class.

## The target

With true stationary shares π and λ=det P, adjacent change probability
is π₀P₀₁+π₁P₁₀. At lag j it is 2π₀π₁(1−λʲ), by powers of the
two-state transition. For a true block of n starts the permutation
mean per edge averages these lag probabilities with weights
2(n−j)/(n(n−1)). Since |λ|<1 and n≥3, the sign of observed minus
permuted in expectation is minus the sign of λ. Keep zero separate.
This comparison does not establish a response by a listener.
