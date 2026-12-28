# Which combinations of checks suffice?

T-4317 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

[Follow-up plan](mixed-plan.md) · [Word identity](compact.md) ·
[Separation argument](length.md) · [Results and replay](README.md)

## Rule for any menu of designs

An adjacency check tells whether the number of missed starts
was zero. A parity check tells whether it was even. At most one
check is made at each interior gap. We keep the original model
without insertions. Let an offer (a,p) allow up to a adjacencies
and p parities on one retained window. Different offers may be
used on different windows sampled from the **same mixture**.
Allow any adaptive order and choice of check so long as the
counts along each path lie under some offer. A menu includes
all smaller offers coordinatewise since checks can be skipped.

Write n=2r−1. For the entire class, with unrestricted nuisance
variation at each visible level, the following condition is
**necessary and sufficient** for identifying both signs.

> For at least one integer t from 0 to n the menu contains both
> **(0, 2t)** and **(n−t, t)**.

When the condition holds, 3n+5 retained marks suffice to recover
the whole support of visible levels. This is a sufficient length
for the menu. If it fails, even all retained lengths together can
leave a sign question unresolved. Specifically, a mixture
with both signs can have the same laws for all allowed observations
as one having only positive levels. This is a worst-case guarantee.

* A single rectangle with maxima a,p works exactly when 2a+p≥2n.
  For example choose t=max(0,n−a).
* If an adjacency costs two units and a parity one, with a common
  limit per window, minimize max(2t,2n−t) over integer t. The
  minimum is ceil(4n/3), attained for t=floor(2n/3) for every n.
  This is a hypothetical exchange rate.
* For r=2, n=3 and a limit of four, four parities on one design
  and one adjacency plus two parities on another suffice. No
  single rectangle costing four works. At r=3 use t=3 and cost
  seven. The improvement uses different experiments, without
  requiring any adaptation after reading the marks.

## Sufficiency

Use R,Q,C,K,L,B,b,q,A and h_A of the [two-copy identity](compact.md).
A factor R before a consumed mark scores the indicator of true
adjacency, since R times R⁻¹Dₓ equals Dₓ. A factor C there scores
the signed parity. Every update in the [slot table](mixed-check.md)
uses at most one Q from B in the pair. Each gap operator either
precedes that Q or uses the next compulsory mark. The two
appearances of a slot are separated by actual marks.

Write H=det K and s=2q−1. Use the paired expansions of H, Hλ,
Hs, λ, s and Z=H(λ−s) in that table. With n slots we can
evaluate each H^t λ^j for 0≤j≤n up to the **same** multiplier.
If j≤t, just use powers of Hλ and H. Otherwise expand the j
factors λ=s+(λ−s), stopping at the t-th choice of λ−s. Terms
stopping early use t linear factors Z and at most n−t direct
adjacency factors. Other terms use at most 2t parities.
For t=0 use λ^j directly. The [full derivation](mixed-check.md)
includes coefficients, all distinct interior placements and an
optional shorter window construction.

Consequently the score for a given A has expectation within a
regime of

    b³ h_A² det(A)^(n−1) H^t λ^j.

Summing the three choices of A gives weights positive precisely
on visible regimes, since H>0. All n+1 population moments now
identify the desired support as in the [main argument](README.md).


## Why a menu missing all these pairs can fail

Fix Q=diag(1,0) and one visible M in the open family of the
[length proof](length.md). Vary only the four entries of K=I+C
in its neighborhood. Here

    H=det K,      G=H−2K₁₁,      λ=−G/H,
    C=K−I,        R=2(I−K⁻¹).

In this section s in the length proof denotes the Schur complement
d−xy/(1+a) there, not the retained factor 2q−1 above. In particular
the sign boundary corresponds to that Schur complement being one.

Suppose the condition fails. Then neither (n,0) nor (0,2n) is
allowed, so the menu is bounded. An observed answer at one gap
is affine in C or R. Thus even as the number of retained marks
ranges over **all** lengths, all observable word probabilities
and the constant one lie in the finite-dimensional span of products

    entries of K to degree p times entries of K⁻¹ to degree j,
    for (j,p) in the menu.

Indeed after expanding every factor we have individual products
of exactly p entries of K and j entries of K⁻¹ with possibly
smaller counts, allowed by downward closure. All other matrices
are fixed. This also covers complements and adaptive transcripts.
One may take a basis of the span of the actual probabilities
and the constant. Agreement on that finite basis implies agreement
at every finite length. It implies equality in law on infinite
streams as well by the cylinder probabilities.

Assume that the two mixture classes from the length proof were
disjoint on this basis for arbitrarily small positive spacings.
Repeat its convex separation, normalizing coefficients **after**
multiplication by H^J where J is the largest allowed j. This
positive denominator clearing preserves all signs. It gives a
nonzero limiting polynomial divisible by G^n. To see the only
modification needed there, divide by the same monic product
in the Schur complement. The quotient can have higher degree,
but still bounded independently of spacing. The remainder has
degree at most n, and its nonnegative interpolation coefficients
are bounded by their sum as before. Thus all powers below n vanish
in the limit at the boundary. The argument for primitive G applies
unchanged. Since our normalized span is finite dimensional and
closed, on undoing the multiplication we have an actual rational
function f in the original span.

Cancel all common powers of H in f. The polynomial H in four
independent entries is irreducible, being primitive and linear in
K₂₂, and is coprime to G. Thus we can write

    f = G^n W(K) / H^a,      0≤a≤J<n,

with W a nonzero polynomial. If a>0, H does not divide W. If
a=0 this coprimality is unnecessary and need not hold.

**At infinity.** Substitute a generic K times a scalar x.
The largest power of x in f is 2n+deg W−2a. In a product of
degrees p,j it is p−j. At least one allowed p must therefore
be at least 2(n−a), proving availability of (0,2(n−a)).
If a=0 this already contradicts the assumed menu.

**At a rank-one K.** Now a>0. Write f as a sum of the allowed
products and remove all terms with j<a. Multiplying the removed
terms by H^a gives polynomials divisible by H. The remaining
sum multiplied by H^a is consequently also polynomial, and
agrees with G^n W on H=0. On this cone its restriction has
degree at least n along some ray. Indeed there exists a rank-one
K₀ with (K₀)₁₁≠0 and W(K₀)≠0. Otherwise substituting
K₂₂=K₂₁K₁₂/K₁₁ would give zero identically, forcing H to divide
W by polynomial division and primitivity. At xK₀ the restriction
is (−2x (K₀)₁₁)^n W(xK₀).

On the other hand, at a generic invertible xK each remaining
term after multiplying by H^a scales with exponent p−j+2a.
The degree of the **sum polynomial** is at most the largest
such exponent. This step allows all cancellations, even if an
individual term still has a denominator. Restricting that
polynomial to the selected ray cannot raise its degree.
Consequently some offered (j,p) with j≥a has p−j+2a≥n,
hence p≥n−a. We obtain (a,n−a).

Together these imply the required pair with t=n−a, a
contradiction. Thus for sufficiently small spacings there are
finite mixtures agreeing across the menu with different sign
support. Correctness requires a joint law on one regime per
window. Averaging the operators across hidden regimes first
does not satisfy this experiment.

## Explicit fixed-quota obstruction

For a fixed rectangle with 2a+p<2n there is also a direct proof.
Use the level family in the [construction](example.md), keeping
the same retained mark matrices. Multiply each regime's weight
by its own H^a, then renormalize each side. Both normalizers
are the same because H is quadratic in the family parameter
and 2a<2n. Multiplying each transcript probability by H^a
likewise leaves a polynomial of degree at most 2a+p. Each R
uses at most two numerator degrees and clears one H, and each
C uses one degree. The same finite difference therefore
annihilates every transcript. The signs and visibility are
unchanged. These pairs can depend on the rectangle. They do
**not** by themselves prove necessity when the offers may vary.

[Independent checks for the two designs and shorter windows](mixed-check.md).

[Exact lengths at minimum prices](mixed-length.md) improve the earlier bounds.
