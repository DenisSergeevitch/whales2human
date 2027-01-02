# Where should two extra checks go?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

[Study](README.md) · [Initial plan](plan.md) · [Analytic correction](placement-plan.md) ·
[Sign follow-up](ranking-plan.md) · [Computations](placement.py) · [Sign check](ranking.py)

The [visibility bound](proof.md) uses the **true role** at each end of
an accepted pair. Suppose routine labels can be wrong. Would two
additional yes/no judgments, each imperfect, recover this table?

**The original idea failed.** Asking about one endpoint each can
admit opposite directions even with identical probabilities for
all 36 combinations of the two labels and two answers. Asking two
independent questions about the **same first endpoint** recovers the
table whenever its rank is at least two under the assumptions below.
The observations are population probabilities. They do not establish
a correct role for a particular event.

## Assumptions

Each endpoint has a routine label taking one of three values. Use
the same unknown confusion matrix C at both ends, with rows indexed
by the true role. Each row sums to one and has diagonal entry above
1/2. Strict diagonal dominance implies invertibility. It also names
each row once found. An extra binary answer has unknown yes probabilities
r₁,r₂,r₃ all distinct. Write D = diag(r). Outputs must be independent
given the selected pair of true roles and depend only on the role
being checked. Shared evidence, repeated deterministic judgments,
selection using the answers or context-specific error rates can all
break this requirement.

The two-label table is G = Cᵀ H C. Use the same probability denominator
for every subtable below. Retain all label combinations, including
equal labels. For background on latent classes and recovering a matrix
by its eigenvectors see [Allman, Matias and Rhodes](https://arxiv.org/abs/0809.5032)
and [Anandkumar, Hsu and Kakade](https://arxiv.org/abs/1203.0683).

## What works

Keep both usual labels. At the **first** endpoint take two independent
binary answers with probabilities r and s depending on its role. Set
E = diag(s). The s entries must also be distinct. The two questions
can have different rates, or have the same rates with independent
draws. Form the tables for the first yes, second yes and both yes,

    X = Cᵀ D H C,       Y = Cᵀ E H C,       Z = Cᵀ D E H C.

Then the matrix A = Cᵀ D C^(−ᵀ) maps [G,Y] to [X,Z]. These brackets
concatenate columns. If rank H ≥ 2 then [G,Y] has rank three.
Only rank two needs proof. If the columns of H and E H together
still spanned the same plane, it would be invariant under E.
For any strictly positive column u of H that plane would contain
u, Eu and E²u. Their determinant is a nonzero Vandermonde product
times u₁u₂u₃. Contradiction.

Choose any three independent columns to solve for A and check the
rest. Its eigenvectors are the columns of Cᵀ. Normalize each to
sum to one and order by the label of probability above 1/2. Now
H = C^(−ᵀ) G C⁻¹. Check probability constraints, the repeated
answer model and the original tables. In particular with C known,
C^(−ᵀ) Y C⁻¹ must scale each row of H by a single probability.
A rank-one positive H already has R(H) = 1. Its magnitude as a
matrix can remain unknown, but a direction cannot be guaranteed
by the visibility bound.

## What failed at opposite endpoints

For the same test with rates r at each endpoint, let U,V,W be the
label tables with a yes at the first end, second end, and both,

    U = Cᵀ D H C,       V = Cᵀ H D C,      W = Cᵀ D H D C.

The planned map A [G,Gᵀ,V,Uᵀ] = [U,Vᵀ,W,Wᵀ] is correct.
The rank prediction fails because V has the column space of G
when all rates are positive, and Uᵀ that of Gᵀ. At full rank,
U alone with G would suffice. If [G,Gᵀ] has rank three the same
map on its first two blocks suffices. The obstruction is a common
null vector at rank two.

[placement.py](placement.py) checks C with diagonal 4/5 and other
entries 1/10 at r = (1/5,1/2,4/5). It reconstructs C and H on
the main table with R = 8. For the table

    H₂ = [ 1  2  3 ]
         [ 1  1  2 ] / 20
         [ 2  3  5 ]

the rank stays at two with opposite endpoints. It increases to
three for two first-end checks with either s = r or s = (2/3,1/4,1/2).
Both recover H₂ exactly. The script enumerates all joint cells
directly as a second check and uses rational eigenvalues for these
examples. The proof does not require rational parameters.

### A difference that matters under uncertain visibility

Put x = r₁+t, a = t/(x−r₂), b = −t/(x−r₃) and use

    S = [ 1   0    0  ]
        [ a  1−a   0  ]
        [ b   0   1−b ].

Replace H₂,C,r by Sᵀ H₂ S, S⁻¹ C, (x,r₂,r₃). With n = (1,1,−1)ᵀ
one has S diag(x,r₂,r₃) = D S + t n e₁ᵀ. Since H₂ n = H₂ᵀ n = 0,
all four split tables are unchanged. S is a change of coordinates
and need not be nonnegative. The actual probability matrices pass
all checks.

| t | R of true endpoint table | Reverse direction guaranteed at Γ = 9/8 and no hidden role? |
| ---: | ---: | --- |
| −1/100 | 15875/17766 | No |
| 0 | 8/9 | No, equality |
| 1/100 | 12995/14706 | Yes |

All three ratios are below one. This construction alone leaves
open whether split checks at least identify the sign of R(H)−1.

## Opposite signs with identical split data

The following [follow-up](ranking-plan.md) changes the ranking of
the role-specific bit rates. Let r' = (7/10,11/20,79/100) and
v = (3,1,1/2). Define Tᵢⱼ = vⱼ/(r'ⱼ−rᵢ), nᵢ = 1/sum_j Tᵢⱼ
and S = diag(n) T. Let H be H₂ multiplied on both sides by
diag(1/|nᵢ|), normalized by the total mass. Put C' equal to
the confusion matrix with diagonal 98/100 and off-diagonal 1/100.

Compare (H, S C', r) and (Sᵀ H S, C', r'). Both are admissible.
The smallest label diagonal is 2293/4260. The signs of n are
(+,+,−), so H n = Hᵀ n = 0. Because S diag(r') = D S + n vᵀ,
multiplication shows equality of G,U,V,W, hence equality in all
36 cells. Yet the two true ratios are **8/9 and 171419177/171139241**.
These lie on opposite sides of one. Each table is realizable with
no hidden role and Γ = 1 by the row scaling in [the proof](proof.md).

Even without extra bits, an easier collision illustrates the danger
of uncorrected labels. Start with rows (4,1,1), (2,8,2), (3,3,12)
divided by 36. Change H and C as in the previous example with S
now the identity except for first row (1−t,t,0). At t = ±1/20,
the same G hides R equal to 82/77 or 52/57, respectively.

## If the ranking of the yes probabilities is known

An extra piece of information repairs the **sign** in the difficult
case. With rank H = rank [H,Hᵀ] = 2, the sign of

    Δ(H) × product_{i<j} (rⱼ−rᵢ)

is observable. Here Δ is the forward product minus the reverse product.
A known ordering of the three rates therefore gives the sign of R(H)−1.
It does not repair the unknown magnitude needed for a general Γ or ε.
In all ranks, G,U,V suffice for the sign under this ranking assumption.
These three tables could use one extra question per sampled pair if
the endpoint is chosen independently, its side recorded, and the same
test used in representative samples on both sides.

**Proof.** Write n for a common nonzero right and left null vector.
For J(n) the skew matrix with entries 12,23,31 equal to n₃,n₁,n₂,
write H−Hᵀ = ξ J(n), adj(H) = τ n nᵀ. These representations follow
from the common null vector and rank two. Expanding cofactors gives

    Δ(H) = H₃₁ adj(H)₁₃ − H₁₃ adj(H)₃₁ = ξ τ n₁n₂n₃.

For G use any common null vector m and its corresponding scalars
ξ_G and τ_G. Choose any solution of G L = V. The observable

    ξ_G τ_G det[m,Lm,L²m]

equals det(C)² Δ(H) times the product of the three rate differences
above. To see it, first take m = C⁻¹ n and L = C⁻¹ D C.
Congruence by C multiplies the skew scalar by det(C) and the
adjugate scalar by det(C)². The determinant becomes
det[n,Dn,D²n]/det(C). Now apply the Vandermonde identity.
Any other solution changes L by a matrix with columns proportional
to m. This only adds earlier columns to later ones in the determinant.
Rescaling m cancels between the scalars and determinant. The formula
also covers symmetric H and zero coordinates of n.
[ranking.py](ranking.py) checks both cases and the two collisions.

## Finite caution

The formulas assume exact probabilities. Nearly equal rates or a
nearly singular table can make them very unstable. In fact there is
no uniform finite guarantee when the rates can be arbitrarily close.
Take the two opposing worlds with equal routine-label distributions
above. In each let all rates be distinct but within δ of 1/2.
Couple the labels identically and compare two answers to independent
fair bits. The probability of a disagreement is at most 2δ in each
world by shared uniforms. The difference in any decision probability
over N independent pairs is then at most 4Nδ between worlds.
This applies to either placement and even to a known rate ranking.
The [finite test](decision.md) instead requires a separate guarantee
on the number of incorrect pairs.
