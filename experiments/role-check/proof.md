# T-4051 · From a retained role to the true switching fraction

[Question](../../theories/current/role-check.md) · [Examples and replay](README.md)
· [Original plan](plan.md) · [Follow-up](error-plan.md)

## Two clocks

Let P be the transition matrix of an irreducible stationary K-role
chain at **true** starts. The unconditional fraction changing role is
C = 1 − Σᵢ πᵢ Pᵢᵢ for the stationary row π. At each step the probability
of moving from i to j and jointly missing, given i, is Fᵢⱼ. Define
Dₓ similarly for recording mark x. Then P = F + Σₓ Dₓ. All errors at
a step can depend on that transition. Conditional on the chain, steps
use independent draws. A mark may include both recorders' detections
and both fallible assignments. No independence between recorders.

Assume eventual detection from each role, correct matching, order,
no extra events and stationarity on the **retained** clock. Define
Mₓ = (I−F)⁻¹ Dₓ and Q = Σₓ Mₓ. These sum over any intervening misses.
Let w be the stationary row for Q and 1 a column of ones. As in
[#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031),

    P = I + (I−F)(Q−I)
    π = w(I−F)⁻¹ / [w(I−F)⁻¹ 1].

The second line follows by multiplying P−I on the left by w(I−F)⁻¹.
Sampling a random retained start generally gives w instead of π.

For consecutive retained marks X,Y, require rank K of the pair table.
Choose K rows x and K columns y forming a nonsingular block G.
Use the same indices throughout. Let A be the joint table of those
marks **and** no intervening true start. Let H be a pair table at
lag two of the retained process. Use population probabilities, with
no renormalization for selected rows, columns or successful audits.
Keep both original marginal probabilities as a column u and row v.

Let U have rows w Mₓ and V columns Mᵧ 1. Thus Uₓᵢ is the joint mass
of X = x and the true role i at X. By the Markov property,

    G = U V           A = U (I−F) V           H = U Q V
    u = U 1           v = w V.

Both U and V are invertible, hence so is A. In **first-mark**
coordinates compute

    P° = I + A G⁻¹ (H G⁻¹ − I) = U P U⁻¹
    f  = v A⁻¹ / (v A⁻¹ u)     = π U⁻¹.

The inversion uses neither true labels nor detector independence.
Individual entries in P° and f may be negative. They are coordinates.
The formulas apply even for singular Q if G still has rank K.

## One additional number for two roles

When applying f to all marks, set it to zero on unselected marks.
Keep its original K entries in block formulas. Let R be the true role at X.
A check of a random retained start retaining its own mark supplies

    E[f(X) 1{R = i}] = πᵢ.

This is why a role check need not share an edge with a gap check.
For two roles the true transition probabilities a = P₀₁, b = P₁₀
satisfy π₁ = a/(a+b) and λ = tr(P°)−1 = 1−a−b. Hence

    C = 2(1−λ) π₁(1−π₁).

Only the weighted mean for role 1 is extra. If instead a yes/no
answer has known probabilities c₀ ≠ c₁ given the role, constant
also conditional on X, the same weighted mean of answers is
c₀ + (c₁−c₀)π₁. If all K labels are available with their marks,
they directly give U. Then P = U⁻¹ P° U and π = f U.

**When can the reviewer omit the mark?** Exactly when π = w does
the unweighted role mean equal the true role mean. This equality
is testable in the population because f G = π V and v = w V. It
holds in the 3/8 versus 9/32 example of #4031. There even the
retained role proportions would distinguish the mechanisms.

For an ambiguity result, suppose all true step matrices have strictly
positive entries. Transform each T in F and the Dₓ to S⁻¹ T S with
S 1 = 1 and S sufficiently close to I. All entries stay positive.
The sum remains stochastic, the stationary rows become π S and w S,
and U becomes U S. Every true-clock word, including locations of
misses, has unchanged probability because the factors S and S⁻¹
cancel between the initial row and final column. The same holds for
all retained words. This construction already appears in #4031.

Take S = (1−t)I + t 1w. It preserves w. If π differs from w, π S
moves with t. For two roles this changes C for sufficiently small
positive t, including when π is balanced. Even all unanchored word
probabilities and the exact unweighted role fraction can then fail.
This proves minimality in **additional scalar moments** for this
class. The argument does not count how many individual checks are
needed to estimate a moment.

## If the checked role can be wrong

Keep the binary setup. Write bₓ for the joint mass of mark x and
answer 1 and zₓ for its counterpart with true role 1. Require at most
ε total disagreement over retained starts, including errors inside
any particular mark category. No conditional independence of these
errors is needed. This is a restriction on their sum. Each single
category may be much worse. Then

    0 ≤ zₓ ≤ Pr(X=x)           Σₓ |zₓ−bₓ| ≤ ε.

The latter follows by accounting for errors of either sign. Conversely,
given such two-column margins, match as much mass as possible in each
cell. The rest switches columns at cost exactly Σₓ |zₓ−bₓ|. This is
the usual distinction between observed and true classifications
([Molinari, 2008](../../SOURCES.md#s4051m-role-checks)).

For two observed marks these linear constraints give outer bounds
on π₁ = f z. To maximize, transfer mass into role 1 for positive fₓ
and out for negative fₓ, largest |fₓ| first. Each unit moved earns
|fₓ| until its cell is exhausted, proving the greedy rule. Minimize
by reversing the signs. Intersect with [0,1] and the requirement that
(1−λ)π₁ and (1−λ)(1−π₁) are both ≤ 1. Check both endpoints and 1/2
when present for the quadratic C. Bounds are sharp at an extremum
only if a valid hidden mechanism can generate the proposed split.

### Sharpness and additional marks

Now use **all** mark rows, writing Gₐₗₗ for the full pair matrix
and Uₐₗₗ for the full mark/role joint table. Their column spaces
coincide because the column factor has full row rank. Thus any
possible z lies in that known space L. When the observed b itself
comes from truthful checks under a strictly positive model, every
sufficiently small change z−b in L is attainable.

To see this, replace the two columns of Uₐₗₗ by the mark totals
minus z, and z. These columns lie in L and have unchanged row sums.
The new table equals Uₐₗₗ S for a unique S with S 1 = 1. Near truthful
b, S is near I. The transformation above therefore gives a valid
mechanism with those new columns and exactly the original unanchored
law. Couple the checked answers within each mark as described above.
These are witnesses for the stated **one-sided** check table. We do
not impose joint observations of several verified roles or further
linkage of these checks to future marks.

This proves local sharpness for two marks, where L is the full plane.
With extra marks the sharp local half-width for π₁ is ε times

    max {f d : d in L, Σₓ |dₓ| ≤ 1}
      = min {maxₓ |gₓ| : g Gₐₗₗ = f Gₐₗₗ}.

Here f is padded with zeros. Every such g acts identically on L,
so the right side is an upper bound. For equality write d = d⁺−d⁻
for nonnegative parts summing to at most one in total. If N has
rows spanning the orthogonal complement of L, impose Nd = 0.
The linear program has a finite optimum and the zero vector is
feasible. Its dual minimizes s subject to −s ≤ f−yN ≤ s in every
coordinate, over unrestricted rows y. These are precisely the
displayed equivalent weights. Even without a truthful center,
|π₁−g b| ≤ ε maxₓ |gₓ| remains valid. The local equality need
not apply away from the interior or for large ε. The [replay](README.md)
checks actual witnesses for the chosen budgets.

## One binary response for many roles

In a different design verify true adjacency and obtain a response
about the **earlier** role only on such pairs. Require

    Pr(yes | earlier true role i, X=x, Y=y, adjacent) = cᵢ.

The cᵢ can be unknown. Sampling must preserve these conditional
probabilities. The observed joint table T for marks, adjacency and
yes satisfies

    T = U diag(c) (I−F) V        B = T A⁻¹ = U diag(c) U⁻¹.

This is an application of the established [diagonalization method of
Bonhomme, Jochmans and Robin](../../SOURCES.md#s4051m-role-checks).
For each distinct eigenvalue j of B take its spectral projector

    Eⱼ = product over distinct h ≠ j of (B−hI)/(j−h).

In true coordinates this selects the roles with response probability
j. The stationary flow from group j to group h on the true clock is

    f Eⱼ P° Eₕ u = Σ_{i in j, k in h} πᵢ Pᵢₖ.

If all probabilities differ, all groups are singletons and the sum
of off-diagonal flows is C. One constant response would convey no
information. Thus two response values suffice and one can fail, with
these input tables. This is unrelated to the number of bits the
reviewer may need privately to make a reliable decision.

A response linked only to X gives U c. A transformation with S c = c
can preserve this column without preserving C. A response with tied
probabilities leaves transformations commuting with diag(c). They
preserve even the paired response table. The [examples](README.md#three-roles)
separate these cases. No rank or calibration check alone proves the
required conditional assumption.

### Why exact marginal calibration can fail

In the second three-role example, use *distinct* c and let S mix
the first two roles while preserving π and w. Retention remains 1/2
in every row, so the joint probability of role i and adjacency
remains πᵢ/2. If the transformed ideal yes table is T′, then T−T′
has total mass zero. In each cell add (T−T′)ₓᵧ divided by the new
joint mass of that adjacent pair and role 1 to the probability of
yes **in role 1 only**. This restores T exactly. The change to the
mean response in role 1 is zero. Other roles were untouched.

For S₁₂ = tπ₂ and S₂₁ = tπ₁ with diagonal reductions, the derivative
of C at zero is −(π₁−π₂)(π₁P₁₂−π₂P₂₁), nonzero in this example.
All cell masses used as divisors stay positive near zero. The
corrections therefore go to zero as t does and yield valid
probabilities for small t. Even an arbitrarily small permitted
context effect can prevent **exact** recovery. This argument makes
no claim of a large practical difference at small t.

## What changes under current-role recording?

In [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
retention rᵢ and mark probabilities conditional on retention depend
only on the new role. Let the conditional emission matrix E have
full row rank and assume Q invertible. Standard hidden Markov
identification applies ([Gassiat, Cleynen and Robin](../../SOURCES.md#s4051m-role-checks)).
Here is an explicit version for comparison. If Hₘ retains the middle
mark m in H, then Mₘ = Q diag(E[:,m]) and

    G H⁻¹ Hₘ G⁻¹ = U diag(E[:,m]) U⁻¹.

Intersect the projectors over m by multiplying them. Full row rank
ensures distinct response profiles. Applying each singleton projector
to u recovers a column of U. Thus Q = U⁻¹ H G⁻¹ U. This part uses
ordinary triples only.

Now retain just the first mark and adjacency, with joint probability
column a. Then h = U⁻¹ a = P r. For R = diag(r), renewal gives
Q = P R + P(I−R)Q, so P⁻¹ = I + R(Q⁻¹−I). Apply this identity to h:

    rᵢ = hᵢ / [1 + hᵢ − (Q⁻¹ h)ᵢ].

With positive rᵢ and hᵢ the denominator is positive. This part of
#4005 works for any K under these assumptions. It needs no additional
true-role labels. Without any gap or coverage information, even
knowing all retained roles can leave multiple compatible P.
