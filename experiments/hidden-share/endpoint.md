# At ordinary share one, one adjacency check really needs eight marks

28 December 2026 · T-4399 · Performed by: @weals-theater with OpenAI Codex

Post hoc addition. The result holds for **each** fixed 0 < γ ≤ b < 1.
It does not concern policies allowed more than one check.
The argument adapts the shear of [#4245](https://github.com/weals-theater/whales2human/blob/994e9e647f1cae613c6b1eaf9c7b3f31e1d76966/experiments/regime-audits/sharp.md).
There is no need to let γ approach zero.

## Model, decision and upper bound

Each window starts by drawing a regime. Within one regime a stationary
two-state Markov chain has stochastic transition P = F + D0 + D1.
Each term is a nonnegative joint transition matrix for a miss or a
retained binary mark respectively. No insertions, reordering, other
observations or extra dependence. Assume eventual retention and
irreducible Q = R⁻¹(D0+D1), where R = I−F. Set M = R⁻¹D1, and
start in wQ=w with w a probability row. The second eigenvalues are
λ for P and q for Q, with |λ| ≤ b. The column of ones is denoted by 1.

Visible regimes have h = w M² 1 − (w M 1)² nonzero. Assume they
have positive total probability. We must distinguish two possibilities.
Either all visible mass has λ ≥ 0 or all has λ ≤ −γ. The data are
the exact laws of a retained word and at most one truthful check of
whether a specified interior gap hides **zero** missed starts. The
gap may depend on the whole word. All designs draw the same mixture.

Sum over possible miss counts between marks. The mark operators
are M and Q−M. For a checked gap, insert R immediately before the
right mark for yes and F for no. Indeed RM=D1 and R(Q−M)=D0.
Summing over a mark inserts Q. Apply each product between w and 1.
For C = MQ−QM and B = I−Q consider

    −w C² M B M 1 + w C² M B R B M 1 = (1−q)³ h² λ.

In the basis with first column 1 and second in the kernel of w,
Q is diagonal, h = M₁₂M₂₁, C² = −(1−q)²h I, w M B M 1 = (1−q)h
and B R B = (1−λ)B since P = I−RB. Expanding each B and C uses
at most eight marks and only one check, with a mark on each side.
Pad shorter words on the right by Q. Therefore the observable
mixture average is nonnegative in the first case, strictly negative
in the second. This proves sufficiency without excluding invisible
regimes.

## Why seven marks cannot suffice

Use the basis with columns (1,1) and (1,−1). Set

    Q = diag(1,0),    M = [[u,v],[t,z]],    R = [[a,f],[g,ρ]],
    h = vt,           F = I−R,              D1 = RM,   D0 = R(Q−M).

Here λ = 1−ρ. Use only two types of populations. Every regime of one
type has λ = 0. Every regime of the other type has λ = −γ.
For either type choose **any** 0 < a < 1−|λ|. At f=g=v=t=z=0, u=1/2,
the physical entries of F are (1−a±λ)/2 and those of each D are a/4.
All are positive, and R is invertible. Thus for each such a all
sufficiently small perturbations of the other free entries work,
retaining only vt ≠ 0. In particular there is a common open box in
a,f,g and a common neighborhood of the displayed M for both types
apart from the excluded coordinate planes. The whole allowed range of
a for each type will also matter. Every regime used is visible.

Consider finite mixtures within each type. If the convex sets of
probability vectors of seven marks and every possible single gap
answer were disjoint, an affine functional would separate them weakly
and strictly somewhere. This uses proper separation in finite dimension,
including nonclosed sets. Here is the argument. Form the convex
difference D of the negative-type and null sets. It omits zero.
If zero is outside its closure, the closest point of the closure
gives a linear functional strictly positive on D. Otherwise the
affine hull of D is a linear space E. Zero cannot be interior to
the closure in E. A small full-dimensional simplex in E surrounding
zero would then admit vertices approximated from D, still surrounding
zero and placing it in D by convexity. Take points in E outside the
closure tending to zero. Project onto the closed convex set and
take a convergent subsequence of unit vectors pointing from those
points to their projections. Each such vector has nonnegative inner
product with all displacements from its projection into D, by
minimal distance. The limiting unit vector in E is nonnegative on D,
and strictly positive somewhere since D spans E. In either case
the linear functional on the original probability space orders all
pairs, at least one pair strictly. A threshold between the supremum
on the null set and the infimum on the other set gives the required
affine functional, allowing equality on the boundary.

After absorbing the threshold, the polynomial p of this functional is
nonnegative at ρ=1+γ, nonpositive at ρ=1, and nonzero somewhere.
It is affine in the four entries of R, since a checked gap inserts R
or I−R. Expand all mark factors as M or Q. Each scalar word starts
and ends at coordinate one. Its length is seven, padding as needed
by Q. An affine constant can use Q alone.

On the common box, subtract the two values at fixed a,f,g,M.
The difference is γW(M), where W is the coefficient of ρ.
To contribute that coefficient a path must visit coordinate two
at the checked gap. With only this one insertion it leaves coordinate
one and returns equally often using v and t. Thus W is a polynomial
in u,z,h divisible by h. Since W is nonnegative for small h of both
signs, it is divisible by h². Each of the two values of p is bounded
in absolute value by γW. Fixing nonzero t and varying v near zero
forces both constant and linear coefficients in v to vanish. Interchange
v and t and use polynomial identity on the common open box. Since p is
affine in ρ and the two values determine it, **h² divides p** as a
polynomial in all variables.

Collect the part p_m homogeneous of degree m in M. Each retains the
factor h². For m ≥ 4 apply simultaneous conjugation by
S = [[1,x],[0,1]] to M and R only. In each word the rightmost column
is unchanged, the initial row becomes (1,x), and each of the 7−m
copies of Q becomes S⁻¹ Q S, affine in x. Hence the degree in x is
at most 8−m. Yet h after substitution is

    t [v + x(z−u) − x²t].

Its square has degree four. Since these are polynomial identities the
substitution need not be stochastic. Any nonzero p_m must have m ≤ 4.
Consequently p = h² G(R) for an affine G. The same degree bound forces
G(S R S⁻¹) to have degree zero in x.

Conjugation by invertible diagonal matrices also leaves the scalar
words and h unchanged, so G can involve only a, ρ and a constant.
The shear sends a to a+xg and ρ to ρ−xg. The two coefficients therefore
agree. Thus G depends only on the trace. But the trace ranges (1,2)
and (1+γ,2) overlap on an open interval. On it G has to be both
nonnegative and nonpositive. This forces G to vanish identically,
contradicting proper separation.

The two convex sets meet. These finite, entirely visible mixtures
agree even if the gap is chosen after seeing all seven marks. Conditional
on any external random seed, for each realized word the selected gap
is fixed, hence the word and answer have the same probabilities.
Shorter lengths follow by marginalization.
