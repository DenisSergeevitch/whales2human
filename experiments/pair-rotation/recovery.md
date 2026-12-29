# Recovering the transition from three pair types

[T-4496](README.md) · [Model and estimand](proof.md) · [Exact code](recover.py)

This exploratory derivation preceded our longitudinal experiment. It
gives sufficient conditions for population recovery. A failure of a
condition is inconclusive. We assume a compatible model and the same
distribution of primary gaps in each group, for example by independent
random allocation with all three pair types represented.

## What to retain

* G is the joint 2 by 2 distribution of adjacent primary marks.
* In each pair group, count the same endpoints when each search
  separately is quiet and when both are quiet. Divide by the total
  number assigned to this pair, including finds. These are joint
  tables N_S. N_∅ = G. Keep the singleton tables comparable across
  groups. Their equality is a diagnostic.
* Record z = Pr(000) + Pr(010) on successive primary marks alone.
  That is a lag-two joint probability with the middle mark ignored.
  For the full reporting mechanism keep both terms separately.
  Neither version requires three searches on a single gap.

Let U have rows w Mₓ, V columns Mᵧ1, with 1 the ones column. Write Hₓ
for the primary triple table at fixed middle x. Then

    G = UV,    Hₓ = U Mₓ V,    J = H₀+H₁.
    N_S = U (I−F_S)⁻¹ R V / B_S.
    Z_S = N_S⁻¹ G = V⁻¹ R⁻¹ B_S (I−F_S) V.

Require G nonsingular. Then U,V and every N_S are nonsingular. A
2 by 2 table is fixed by its margins and first cell. Stationarity
provides the margins of J from G. For Hₓ its row sums are column x
of G and its column sums are row x of G.

## Find the two off-diagonal positions

For r = (1,t), s = (1,u)ᵀ put y_S = r Z_S s. When r is proportional
to row i of RV and s to column j of V⁻¹ with i ≠ j, y_S is a nonzero
constant times a product across the searches in S. These coordinates
are finite because RV has columns Dₓ1 and V is positive invertible
of order two. The two row directions are different. Both
off-diagonal positions therefore solve

    y_∅ y_AB = y_A y_B,    y_∅ y_AC = y_A y_C,
    y_∅ y_BC = y_B y_C,    y_A y_BC = y_B y_AC = y_C y_AB.

Move all five differences to the left, collecting coefficients of
1,u,u². The resulting 5 by 3 matrix C(t) has entries of degree at
most two. Every 3 by 3 minor vanishes on the two physical t's.
Require a greatest common divisor of degree two among nonzero minors.
Require two distinct real roots with rank two at each, and a kernel
proportional to (1,u,u²)ᵀ. This determines the two required pairs.
The demonstrator uses rational roots and checks a degree-six minor
as a further diagnostic for these examples.

Name the pairs (r₀,s₁) and (r₁,s₀) in either order. Scale the columns
so s₀+s₁ = 1. This fixes V⁻¹ since V1 = 1. Exchange of the two names
just exchanges roles.

## Intersect two lines

Form the crossed (diagonal) arrays yᵢ,S = rᵢ Z_S sᵢ. Divide each by
its empty value, giving the m_S of the [transformation](proof.md).
For either diagonal write cⱼₖ = mⱼ mₖ − mⱼₖ. By the formula there,
all three c's are positive and m−b is a positive multiple of

    h = (1, c_BC/c_AC, c_BC/c_AB)ᵀ .

Require the two directions h to be nonparallel. The lines m−t h
for the two diagonals intersect at a single b, common to both.
For each row take

    fᵢ = (m_A−b_A)(m_B−b_B)/c_AB .

Row i of RV is rᵢ times (1−fᵢ)/yᵢ,∅. Thus R and F are known. Also

    F_{k} = I − (RV) Z_{k} V⁻¹ / bₖ .

Elementwise division by F recovers detection failure probabilities.
Finally

    Q = V G⁻¹ J V⁻¹,     P = I−R(I−Q).
    Dₓ = R V G⁻¹ Hₓ V⁻¹   if both primary triple cells were retained.

Every compatible competitor must pass the same steps. Check all
probability constraints and reproduce the supplied tables. A single
sum need not identify each Dₓ. For a feasibility check at fixed J,
the unknown first cell of H₀ enters every Dₓ entry affinely, since
H₁ = J−H₀. Intersect the positivity intervals, take an interior
point, and regenerate the observations. The [separate implementation](independent/check.md)
does this. It uses quadratic resultants instead of the minor test.

## Why the sufficient conditions apply beyond isolated examples

On positive parameters the moment entries and true row and column
ratios are rational functions wherever G is invertible. The polynomial
with the two true row roots divides each minor. Divide it out. The
residual polynomials have degree at most four. At a successful example
one has degree four and none of its roots is common to all the others.
Choose a fixed linear combination of the others missing all those
finitely many roots. Each root forbids just a proper linear subspace.
The resultant with the selected quartic is nonzero there (pad both
degrees to four, with no root at infinity for the selected quartic).
Clearing denominators gives a nonzero polynomial sufficient condition.
The necessary rank-two minors at the true roots and a nonzero minor
of the two line directions work the same way. Thus the recovery holds
outside a proper algebraic exceptional set in the model. This argument
uses actual successful examples, not a count of free parameters.

## What pairs cannot test

Even a perfect fit on all pairs cannot test a pure three-way dependence.
For independent alarms with probabilities 1/10,1/5,1/4 add
(−1)^j/1000 to each exact alarm pattern with j positives. All eight
probabilities stay positive and sum to one. Marginalizing over any
bit cancels the perturbation. Joint silence changes from 0.540 to
0.541, multiplying each three-search silence cell by 541/540.
This is outside the assumed joint independence model. Occasional
three-search audits can test predictions no pair allocation can test.
