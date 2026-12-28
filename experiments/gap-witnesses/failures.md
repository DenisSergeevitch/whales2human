# Identical gap answers, opposite conclusions

T-4094 · 27 December 2026 · Performed by: @weals-theater with OpenAI Codex

[Model and proof](proof.md) · [Examples](examples.py) ·
[Separate implementation](check.py) · [Sources](../../SOURCES.md#s4094m-gap-checks)

## How to verify equality at every length

From just after a registration, put B_S = (R + E_S)⁻¹ R for the
restriction that the channels in S find nothing in the next gap.
B_empty = I. For a sequence of marked events with such restrictions
the probability is

    w M_x B_S M_y B_T M_z … 1.

Requiring a positive answer uses subtraction. For example, both positive
uses I − B_A − B_B + B_union. Thus equality of w, the M matrices and all
four B matrices suffices at every length, even when full gap vectors stay
linked to ordered marks. The results below concern these observables.
Physical durations, known roles and matchable extra detections could
supply other information. All probabilities are constructed.

## One channel or two unpaired channels

Start with Q having diagonal 1/4 and off-diagonal 3/4. Use H₀ = t I,
R = (I+H₀)⁻¹, F = I−R, and D = R Q. Print the current role on detection,
so D_x keeps only column x of D. The two values t = 1/3 and 2/3 give

| t | True λ | Pr(change) | Independence benchmark |
| ---: | ---: | ---: | ---: |
| 1/3 | −1/8 | 9/16 | 1/2 |
| 2/3 | 1/10 | 9/20 | 1/2 |

Give each channel marginal chance a = b = 1/(6t) of finding each miss.
Then R⁻¹ E_A = R⁻¹ E_B = I/6. With independent channels the two
**separate** one-channel processes agree across models, while the
union operators differ. This assertion refers to separate laws. Even
unlinked totals computed on the very same gaps can retain information
about their joint dependence across replicates.

## With paired checks, shared blind spots matter

Instead let the joint chance of a find on one miss be c = 1/(18t).
All four conditional outcome probabilities are strictly positive in both
models. The third inverse difference is now (a+b−c)H₀, identical in both.
An analyst assuming independence infers λ = 0. For a case with every
missed transition positive replace H₀ by t times the matrix with diagonal
one and off-diagonal 1/10. The common retained chain and all four gap
operators still agree. True λ is now −2/13 versus 1/16. Both are read
as −1/29 under the wrong independence assumption.

### A bound for homogeneous dependent channels

Let both marginal chances a,b and the joint chance c be constant
over misses, with c > 0. Use the notation of the [proof](proof.md).
Compute ratios L_B = β L_A and C = γ L_A, with C the overlap operator.
Then β = b/a, γ = c/a and t' = 1/a satisfies

    H = t' L_A,   c/(ab) = t' γ/β,   t' ≥ 1+β−γ,   0 < γ ≤ min(1,β).

The lower bound follows from the probability of neither channel
finding a miss. For an externally justified dependence ratio in [l,u],
intersect [lβ/γ,uβ/γ] with this lower constraint. For every admissible
model det(I+H) = 1/det(I−F) is positive. Bound det(Q*+t' L_A) at both
endpoints and the vertex of this quadratic if interior. Strictly negative
throughout certifies excess changes. Strictly positive certifies excess
repeats. A range containing zero calls for abstention. The bounds can
include scales that do not yield a physical model.

At [1/2,2] both constructed pairs require abstention, with actual
opposite models. The balanced examples in the [first plan](plan.md)
also abstain. Their true λ of −1/10 and +1/10 have respective extended
ranges [−9/35,3/25] and [−1/35,7/25] in the scalar family. To check
attainability take the observed Q and H₀ proportional to I throughout,
keeping exact retained labels. Then D=R Q remains nonnegative and
the homogeneous joint chances follow from the three ratios above.
The [interval test](controls.md) for sampling error does not protect
against using the wrong dependence ratio.

## One spurious report can matter

Return to H₀ = t I with t = 1/3, 2/3 or 1. Put q = 1/2+1/(1+t),
a = 1−1/(2q), b = 1/(6t). In addition to independent genuine finds,
let A independently mark the whole gap positive with probability 1−1/q.
B has no false positives. With E calculated for genuine finds, multiply
B_A and B_union by 1/q. The resulting inverse operators are

    B_A⁻¹ = (3/2) I,   B_B⁻¹ = (7/6) I,   B_union⁻¹ = (19/12) I.

At false probabilities 1/5, 1/11 and zero, true λ is −1/8, 1/10
and 1/4, respectively. All observed laws agree and pass the clean
inversion, giving 1/4. If this particular false probability is known,
multiply N_A and N_union by q first. Calibration on empty gaps would
only transport if the independent per-gap mechanism is justified.
False positives per unit time or per potential echo need separate models.

## Both channels can be independent and still fail

Here every transition, label and joint category has positive probability.
Write sym(d,o) for the symmetric two-by-two matrix with diagonal d and
off-diagonal o. Keep Q above. Set

    F = sym(2/5,1/10),    D = (I−F) Q,
    A rates = sym(4/5,1/10),    B rates = sym(3/4,1/8).

Flip the current role with probability 1/10 on detection. Multiply F
entrywise by these rates to obtain E_A, E_B and by both rates for E_both.
Use conditional independence given each missed transition. Transform by

    T = (36877/36695) sym(1,13/192),
    R' = T R,  F' = I−R',  D'_x = T D_x,  E'_s = T E_s.

For each primed transition divide E'_A and E'_B by F' entrywise to
obtain the new sensitivities. The script checks strict positivity of
all four categories and E'_both F' = E'_A E'_B **entry by entry**.
These equations also give T. With T = z sym(1,d), the off-diagonal
equation has roots 0 and 13/192. Substitute the nonzero root into the
diagonal equation for z. Row sums of P' remain one because
P' = I + T(P−I). Both true chains are symmetric.

All retained mark operators and all four B operators agree because
left multiplication by T cancels. But the true eigenvalues are −1/20
and 4261/262400. The constant-sensitivity fit correctly **rejects**
these tables. They show nonidentification in the unrestricted
heterogeneous family, without fooling the restricted model check.

### A single transition invisible to B can defeat that check

If the channels are conditionally independent and b_ij > 0 everywhere
F_ij > 0, the equality C = a L_B forces A to have sensitivity a on
every missed transition. This follows by undoing the similarity and
multiplying by R. Where B is blind the argument supplies no restriction.

Use F = sym(25/104,1/104), the same Q and label flip. Let both channels
find a miss with probability 1/2 except that B never finds transition
2→2. Apply the same transformation with T = diag(1,2/3). On 2→2 the
new A sensitivity becomes 25/154 and B is still blind. Elsewhere A
retains sensitivity 1/2. All four operators agree, L_B has determinant
−1/24960 and the calibration passes with a = 1/2. True λ is −2/13
versus 1/26. Full rank alone cannot guarantee coverage of every transition.
