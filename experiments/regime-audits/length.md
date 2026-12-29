# Fourteen retained marks are necessary and sufficient with three checks

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Exploratory extension after the initial plan and publication of
[T-4245](https://github.com/DenisSergeevitch/whales2human/pull/4245).**
The original 19-mark construction and the shorter, example-specific
tests were known. The finite computations below check the new
algebra. The general lower bound is an existence proof.

## Statement

Use the stationary retained-window model of T-4245 with a binary
mark score fixed in advance. In one regime, F is the two-state joint
matrix for a miss and D₀,D₁ are the joint matrices for the two
recorded scores. Write P=F+D₀+D₁ for the irreducible true chain,
R=I−F, M=R⁻¹D₁, Q=R⁻¹(D₀+D₁), wQ=w and w1=1. Here 1 denotes the
constant column. Recording is eventual and w unique. Let λ=tr(P)−1
and q=tr(Q)−1. A regime is visible if its within-regime lag-one
covariance h=wM²1−(wM1)² is nonzero. Count distinct values of λ
on visible mass. Different regimes, even with opposite signs of h,
may share a value. A single regime persists over the entire window.

On at most two visible values, **14 consecutive retained marks**
suffice to tell which signs of λ have visible mass at exact population
precision, with **at most three** answers about the gaps *between*
those marks. An answer says whether its two retained endpoints were
also consecutive true starts. Checks before the first mark or after
the last are unavailable. There is no clock, gap length, longer
unverified word or signal from another part of the same regime.
Which positions to check may vary across windows. Fixed random
assignment independent of the
regime suffices. Stationary sampling includes every selected window.

Conversely, 13 marks do not always distinguish both signs from
positive values alone, even if the exact probabilities for **every**
choice of up to three gaps are supplied. This covers adaptive choices
made after reading the marks and earlier answers. The result concerns
arbitrary mixing laws at each of two levels. It leaves open shorter
windows for a specified recording model, exactly two regimes, or
larger check budgets. It gives no practical sample-size guarantee.

## Upper bound by a two-by-two determinant

Use a basis with first column 1 and second column annihilated by w.
Thus w and 1 become the first coordinate row and column, Q=diag(1,q)
and q≠1. Let B=I−Q. Since P=I−R(I−Q), its second diagonal element
is λ=1−(1−q)R₂₂ in this basis. In particular

    T = B R B = (1−λ) B.

Use three score functions X, 1−X, 2X−1 of the original binary mark X.
Their respective matrices A are M, Q−M, 2M−Q. For each of these
matrices take the difference

    w A B A² B A⁴ B A 1  −  w A B A³ B A³ B A 1.

For moment j=0,1,2,3 replace the first j of the three B factors
by T in **both** products. Each replacement simply contributes
the scalar 1−λ.

Write gᵢ=(Aⁱ)₂₂ in this basis and e for the second unit column.
The matrix with rows (g₂,g₃), (g₃,g₄) factors as

    [ eᵀ   ] A² [ e  Ae ].
    [ eᵀ A ]

Taking determinants gives g₂g₄−g₃²=A₁₂ A₂₁ det(A)². Each B
keeps only the second coordinate and contributes 1−q. The outer
marks supply A₁₂ A₂₁. Thus the difference for moment j is

    (1−q)³ (A₁₂ A₂₁)² det(A)² (1−λ)^j.

In particular the weight is nonnegative. For M write its entries
as (u,v) and (t,z) by row. Then h=vt. The three off-diagonal
products are h,h,4h. If all three determinants vanished, the
polynomial det(M+bQ) would vanish at 0,−1,−1/2. Its coefficients
are det(M), z+uq, q. Their simultaneous vanishing forces h=0.
The sum of the three weights is therefore positive exactly on
visible regimes. This includes q=0 and singular individual masks.

Sum the three statistics and retain the original mixture weights.
The four means are moments of 1−λ under one and the same positive
measure. The binomial transform gives the moments of λ under that
measure. For at most two distinct support points these determine
the support. Explicitly, let m₀,…,m₃ denote the transformed moments.
Zero mass gives no visible value. If m₀>0 and m₀m₂=m₁², the single
value is m₁/m₀. Otherwise solve

    [ m₀  m₁ ] [ c₀ ]   [ −m₂ ]
    [ m₁  m₂ ] [ c₁ ] = [ −m₃ ].

The monic quadratic with these constant and linear coefficients
vanishes on the support. Its integrals against 1 and x are zero,
and these functions span all functions on two distinct points.
Its roots give the two values. In particular the test for both
strict signs is m₁m₃−m₂²<0.

### Which events to measure

Expand B as I−Q and T as (I−Q)R(I−Q). Each A uses one scored mark.
Q consumes one unrestricted mark. I consumes none. R imposes
adjacency at the gap before the next consumed mark, whether scored
or unrestricted. Indeed R times its ordinary mark operator gives
the joint operator with adjacency. Use the actual indicator of
that answer. An answer of nonadjacency gives contribution zero.
The number of marks is at most 8+3+j≤14. Every R has a mark on
each side and consecutive R factors have at least two intervening
marks. No two checks compete for one gap. Pad with unrestricted
trailing marks to length 14.

For a concrete bounded experiment choose j in advance or independently
at random and stratify by it. Given j, draw uniformly among the three
score functions, two products and 2^(3+j) expansion choices. Multiply
the product of the eight scores and the j adjacency indicators by
the expansion sign, the subtraction sign and 6·2^(3+j). The conditional
mean given j is the desired summed moment and the absolute value
is at most 384. This is a length bound. The earlier, longer adaptive
design has much smaller score bounds.

## Why thirteen can fail

The proof has two parts. First, any universal separation at length
13 would put a nonzero polynomial of one particular form in the
space of observable probabilities. Then a degree count rules it out.

### A small open family of admissible sources

It suffices to use binary recorded marks and q=0. Work in the fixed
basis with columns (1,1)ᵀ and (1,−1)ᵀ. Use the matrices

    Q = diag(1,0),    M = [ u  v ],    R = [ a   b  ].
                          [ t  z ]        [ c  1−λ ]

Back in the original coordinates set F=I−R, D₁=RM and D₀=R(Q−M).
At u=1/2, a=3/4, v=t=z=b=c=λ=0 all entries of F,D₀,D₁ in the
original coordinates are strictly positive. For example F has all
entries 1/8 and each D has all entries 3/16. Their sum has unit
row sums throughout because Q1=1 in those coordinates. A sufficiently
small open box about this centre therefore gives admissible laws
with the same retained Q and w, eventual recording and irreducible P.
For visibility require v and t nonzero. Keep both signs of each.
The box of nuisance coordinates η=(u,v,t,z,a,b,c) is the same at
every sufficiently small λ.

### What separation would require

For each component let y(λ,η) be the finite vector of all joint
probabilities on 13 marks, for every fixed selection of zero through
three distinct interior gaps. Words of fewer marks are marginals.
Include every word and answer pattern. In products between the first
coordinate row and column, each mark uses M or Q−M. Each inspected
gap inserts R or I−R before its right mark. Every entry of y is a
polynomial with total degree at most three in the entries of R.
The finite-dimensional space V spanned by its coordinate polynomials
and the constant 1 is fixed, independent of any proposed levels.

For small δ>0 choose four levels in increasing order

    −δ,  δ,  3δ,  5δ.

Consider two convex sets of probability vectors. One uses finite
mixtures of the first and third levels, the other of the second and
fourth levels. Require strictly positive mass on **both** levels
in each set. Allow an arbitrary finite mixture of the admissible
nuisance coordinates separately at each level.

Suppose the sets were disjoint for a sequence δ tending to zero.
For each δ an affine functional properly separates them, with a
weak inequality throughout and some strict inequality. To see why
closure issues do not interfere, consider the convex set of their
pairwise differences. It omits zero. If its closure omits zero, the
nearest point gives strict separation. Otherwise zero is on the
relative boundary of the closure. Were it interior in that affine
hull, a simplex enclosing zero in its interior could be approximated
by vertices from the difference set, placing zero in the set. A
supporting hyperplane in the affine hull at zero then gives the
desired weak separation with a strict inequality somewhere. This
last support also follows by taking limits of unit normals obtained
from nearest points to exterior points in the hull approaching zero.

Apply this separating functional to y and translate its threshold
to zero. This gives a **nonzero polynomial** pδ in V. By letting
one mixing weight tend to zero the weak inequalities apply to each
individual component. Choose the orientation so that for every
allowed η its signs at the four levels are respectively

    ≥0,  ≤0,  ≥0,  ≤0.

Normalize by the Euclidean norm of the coefficients of the polynomial
in the fixed monomial basis in (λ,η). Normalizing the coefficients
of a possibly redundant linear combination of probabilities would
not guarantee a nonzero limit. By compactness a subsequence tends to
a polynomial p in V of coefficient norm one.

Fix η. Each interpolating polynomial has degree at most three in λ.
Its cubic coefficient is the sum over the four nodes xᵢ of

    pδ(xᵢ,η) / ∏_{l≠i}(xᵢ−x_l).

All four summands are nonpositive. Their sum stays bounded by
coefficient convergence, so every summand stays bounded. In the
interpolation formula the remaining factor is the monic product
of the other three linear factors. It tends to λ³. Thus the limit
is −λ³ W with W≥0. Equality on this open domain gives a polynomial
identity. Total degree at most three in (a,b,c,λ) forces W to
depend only on M. The norm-one limit forces W to be nonzero.

### A degree obstruction

Write r=R₂₂=1−λ as a free variable again. Take the part homogeneous
of degree three in R and of degree m in M. The resulting identity is

    r³ W_m(M) = a linear combination of words,

where W_m denotes the corresponding homogeneous part of W. Each
word contains m factors M, 13−m factors Q, and three R factors at
distinct interior gaps, between the first coordinate row and column.
An affine constant contributes nothing here. These are formal
polynomial identities, so matrices outside the admissible box can
be substituted in them without being proposed as probability laws.

Set R equal to the matrix with only entry (2,2) equal to one. In
each surviving coordinate path at least one excursion from the
first coordinate to the second and back is required. Each such
excursion uses one factor v and one factor t. Hence W is a
polynomial in u,z,h=vt divisible by h. Its nonnegativity on both
sides of h=0 throughout the small box implies divisibility by h².
The coefficient of h must vanish on an open set in u,z. These
divisibilities apply to each W_m by homogeneity, with h counted
as degree two.

Return to the word identity with **arbitrary R**, including c≠0.
Conjugate **M and R alone** by H, replacing each A by H A H⁻¹,
where H has rows (1,s), (0,1). In a word, move the conjugations
to the fixed factors. The initial row becomes (1,s), the final
column stays fixed, and each Q becomes H⁻¹ Q H, affine in s.
Thus the degree in s is at most 14−m. On the left r becomes r−sc
and z becomes z−st, while S=tr M and D=det M are fixed. In
coordinates (S,D,z) one has u=S−z and h=z(S−z)−D. These are
invertible polynomial changes of coordinates from (u,h,z).
Taking generic t,c≠0, each nonzero W_m must satisfy

    3 + deg_z W_m(S,D,z) ≤ 14−m.

There is no loss through a vanishing leading coefficient. The
variables S,D,z can be chosen freely for t≠0 and the leading
coefficient of (r−sc)³ is nonzero. Since h² already has degree
four in z at fixed S,D, every nonzero term has m≤7.

Finally put z=0 in the coordinate-path calculation with R supported
only at (2,2). There must be a mark between successive checked
gaps. Neither M nor Q now has a nonzero (2,2) entry. Thus three
such gaps require at least three separate excursions, giving a
factor h³. Since m≤7, the only possible power at z=0 is exactly
h³. Nonnegativity for both signs of h forces W(u,0,h)=0. Varying
z through zero at fixed u and h then forces the linear coefficient
in z to vanish as well. This gives the additional factor z² in
each W_m. Therefore every nonzero term is divisible by h²z².

That factor has degree six in the entries of M, requiring m≥6.
It also has degree six in z at fixed S,D, requiring m≤5 by the
displayed inequality. This contradiction proves that no such
sequence of separating polynomials exists.

For all sufficiently small δ the two mixture sets therefore meet.
Each side uses exactly two visible values with positive mass on
both. One side has both signs and the other only positive values.
The common vector includes every joint event with at most three
interior answers. Conditional on external randomization, an adaptive
transcript is determined by the word and answers at the positions
it actually visits. Summing consistent events preserves equality.
The construction is existential and gives no numerical choice of δ.

## A shorter explicit obstruction and exact checks

For a concrete obstruction up to seven marks take Q=diag(1,0),
F=diag(1/4,λ) in the same fixed basis. Choose the mark operator

    M = [ 1/2    3/20 ]
        [ ε·3/20   0  ]

with ε chosen uniformly from ±1 once per regime at each level.
Use λ=(−1,2)/32 with weights (1/3,2/3) in one mixture, and
λ=(1/2,5)/32 with weights (8/9,1/9) in the other. In original
coordinates the miss row sums are 1/4, and M and Q−M have entries
from 1/10 to 2/5. Thus the direct operators are nonnegative.
All regimes are visible. The raw λ moments agree through degree two.

Every visit to the second coordinate uses two marks and at most
one factor depending on λ. It also contributes one factor ε.
Averaging cancels an odd number of visits. Up to seven marks the
remaining degree is at most two even with **all** gaps checked.
Eight marks and any three of the four odd gaps do distinguish this
particular pair.

Run `python -BI length.py` here and compare with
[the exact output](length.txt). The [program](length.py) enumerates
10,922 matching probabilities at lengths one through seven. At
length eight it finds variation 59049/819200000000 for each choice
of three of the four odd gaps. Separately it evaluates the upper
construction through the original transition outcomes on 90 laws,
three score functions and eight choices of which positions use T.
All 2,160 equalities hold. In 25 laws both single-mark determinants
vanish while the third score has positive weight. These finite checks
do not establish the general 13-mark impossibility, which uses the
separation argument above.
