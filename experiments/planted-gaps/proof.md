# Blind suppression as a calibration experiment

[T-4506](README.md) · [Design and assumptions](plan.md) · [Code](fit.py)

## The four arms

The symbols match the [paired search model](https://github.com/DenisSergeevitch/whales2human/pull/4496).
A stationary chain on two roles has row transition P = F + D₀ + D₁.
These joint matrices give a miss or one of two primary marks, all
entries positive. Put R = I−F, Mₓ = R⁻¹Dₓ, Q = M₀+M₁ and wQ = w,
w1 = 1. Start at retained events. Define U with rows wMₓ and V with
columns Mᵧ1. The adjacent primary table is G = UV, and the primary
triple table at fixed middle mark x is Hₓ = U Mₓ V. Neither depends
on the randomized review.

Reviewer k has independent per-start sensitivity array aₖ in (0,1)
and one false alarm chance pₖ in [0,1) per presented gap. Set
bₖ = 1/(1−pₖ), eₖ = bₖ(1−aₖ) and
Lₖ = [I−F ⊙ (1−aₖ)]⁻¹, where ⊙ denotes entrywise multiplication.
All gap sums converge by the positive probability of primary
retention. Assume conditional independence as in the plan and the
same array aₖ for naturally missed and deliberately hidden events.

Each of A and B receives ordinary gaps and intervals with one
deliberately hidden retained mark. These are **different** gaps.
Use the joint endpoint tables of silence Nₖ on ordinary gaps and
Yₖₓ on extended gaps with middle mark x, counting silence jointly
with that x. Divide by the total assignments in the arm. Sum over
misses separately before and after the suppressed mark. This gives

    Nₖ  = U Lₖ R V / bₖ
    Yₖₓ = U Lₖ [Dₓ ⊙ (1−aₖ)] Lₖ R V / bₖ .

An interval with a plant has one false alarm opportunity, not two.
The matrices Eₖₓ and Zₖ below use only observable tables. Index 0
in the reviewer slot means no weighting. Assume G invertible, so
U,V and Nₖ also are. Cancellation yields

    E₀ₓ = G⁻¹ Hₓ          = (RV)⁻¹ Dₓ V
    Eₖₓ = Nₖ⁻¹ Yₖₓ Nₖ⁻¹ G = (RV)⁻¹ (Dₓ ⊙ eₖ) V
    Zₖ  = Nₖ⁻¹ G          = (RV)⁻¹ (bₖ I−F ⊙ eₖ) V .

Thus the two possible planted labels yield two separate
multiplicative comparisons across reviewers in hidden coordinates.
The calculation never uses a simultaneous reviewer pair.

## Observable recovery test

For r = (1,t) and s = (1,u)ᵀ form a 3 by 2 array with entries
r Eₖₓ s. For either row direction of RV and either column direction
of V⁻¹ this array is rank one. The scalar ratios across reviewers
are 1, e_A(i,j), e_B(i,j), the same for both columns x. All four
direction pairs exist and are finite. Indeed RV has columns Dₓ1,
and V is strictly positive and invertible of size two.

Each of the three 2 by 2 minors is quadratic or lower in t and u
separately. Collect coefficients of 1,u,u² in a 3 by 3 matrix C(t).
For either true t both distinct physical column directions u give
null vectors (1,u,u²)ᵀ. So C(t) has rank at most one. Require that
the nonzero minors of size two of C(t) have greatest common divisor
of degree two. Repeat with t and u reversed. Require two distinct
real roots on both sides. These are exactly the row and column
directions any compatible alternative must use. The example code
requires rational roots.

Column scalings are determined since V⁻¹1 = 1. Call the resulting
matrix W. With an arbitrary order of the two rows in T (each scaled
to start with 1), try both column orders for W. For each ij, recover
eₖ(i,j) by the ratio of the ij entries of T Eₖₓ W to T E₀ₓ W for
both marks. Require agreement. The diagonals of T W are positive,
the off-diagonals negative, because this is a positive row scaling
of R. Swapping the two columns swaps both signs. Thus there is
at most one admissible orientation for the row order chosen.
Check off-diagonal entries of T Zₖ W equal the corresponding
entries of T W times eₖ(i,j).

Let mᵢₖ be the ratio on the **diagonal** of T Zₖ W to T W,
and fᵢ = F(i,i). Now

    bₖ = mᵢₖ − fᵢ [mᵢₖ−eₖ(i,i)].

For each i this is a line in the plane of the two b's. Require
nonparallel directions. Intersect to get both f's and both b's.
Scale row i of T by (1−fᵢ)/(T W)ᵢᵢ to obtain the actual RV.
Then R = (RV)W, Dₓ = (RV) E₀ₓ W, aₖ = 1−eₖ/bₖ. Recover F,P,p.
Check physical positivity, row sums and regeneration of **every**
table. Any compatible model is recovered up to a common role swap.
A failed test is inconclusive. Nearly parallel directions or nearly
singular G can cause severe finite-sample instability.

In the examples the common-factor degrees are two. For a generic
claim one must also control roots at infinity when parameters vary.
The residual minors, after removing the two true roots, have degree
at most two. If one has degree two and the others share no root
with it collectively, a fixed linear combination of the others can
avoid both of its roots. Only a finite union of proper subspaces
of coefficients is forbidden. The nonvanishing resultant of the two
residuals and the nonzero leading coefficient persist away from
the zeros of polynomials after clearing denominators. True directions
and all table entries are rational functions of the physical parameters.
The same argument works on both sides and the line determinant is
also a rational check. A single verified interior case meeting these
stronger tests suffices to establish recovery off a proper algebraic
exceptional set. [The checks](results.txt) include such a case.

## Why one reviewer can fail at every planting depth

For any string of hidden primary labels x₁,…,xₙ, the joint operator
of that string, a final primary label y and reviewer silence is

    [Kₖ⁻¹(Dₓ₁ ⊙ eₖ)] … [Kₖ⁻¹(Dₓₙ ⊙ eₖ)] Kₖ⁻¹Dᵧ,
    Kₖ = bₖ I − F ⊙ eₖ .

There is exactly one final false-alarm factor. For a positive answer,
subtract from the product of the original M operators. If the
sensitivity on planted starts differs, use its scaled failure array
inside the D products only.

Here is an explicit invariance. Let reviewer A's b increase by δ,
hold e_A fixed, let L be diagonal with Lᵢ = 1+δ/(b_A a_A(i,i)),
and set R′ = L R, D′ₓ = L Dₓ, F′ = I−R′. This is the transformation
from [#4496](https://github.com/DenisSergeevitch/whales2human/pull/4496).
Entrywise K′_A = L K_A, including on the diagonal since
(Lᵢ−1)(b_A−e_A(i,i)) = δ. M stays fixed. **Every** factor in the
display is unchanged, for any string length. The assertion extends
to a sequence of disjoint reviewed interiors by multiplying operators.
Conditioning on recorded labels gives the same decisions for any
adaptive protocol with access only to those labels and past outcomes.

Take P with both rows (1/2,1/2), the miss probabilities and mark
split in [make('boundary')](fit.py), and δ = ±1/1000. The exact
determinants of P′ are ∓81/28000. If λ = det P, the stationary
change probability at lag j is 2π₀π₁(1−λʲ). The shuffle comparison
subtracts a weighted average of lags 1 to n−1 from lag one.
All powers of order at least two are strictly below a positive λ
and above a negative λ. The excess therefore has opposite signs
at every fixed true block size n ≥ 3. One reviewer cannot always
tell them apart, even with arbitrarily many plants per interval.

## A false sign that passes the diagnostics

Add B. Keep b_B, and all off-diagonal e_B, fixed. To make the
ordinary gaps identical set e′_B(i,i) so K′_B = L K_B, that is

    F′(i,i) e′_B(i,i) = b_B − Lᵢ [b_B−F(i,i)e_B(i,i)].

Now two reviewers cannot distinguish the mechanisms on ordinary
gaps, including the entire primary sequence. Thinning or combining
the already available reviews by a common randomized procedure
preserves equality. The same is true if one performs no review
and deletes primary marks only.

With transport, B's planted factors change. Without transport let
B have the same **plant** sensitivities in the positive- and
negative-determinant models, set at those of the positive-determinant
model. Keep the correct natural-miss sensitivities in each. Again
all displayed factors agree for both reviewers. A fit assuming
transport returns the positive determinant on the data generated
with the negative one. In particular agreement with all fitted
tables cannot replace a separate validation of the planting procedure.
