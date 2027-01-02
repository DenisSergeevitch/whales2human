# How many hidden routes can erase a cycle?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

[Study](README.md) · [Plan](plan.md) · [Exact constructions](cycle.py) ·
[Method references](../../SOURCES.md#s4099m-role-cycles)

## The direct target

Fix three local source roles and their order. For any positive 3×3
table A write R(A) = A₁₂ A₂₃ A₃₁ / (A₂₁ A₃₂ A₁₃). Multiplying rows
or columns by positive factors leaves R unchanged. The logarithm is
the sum of three log odds for the forward directions. It concerns a
collection of pairs. It does not count occurrences of a four-event
sequence 1,2,3,1.

Let qᵢⱼ be the stationary probability that a true start has role i
and the very next true start has role j. Use its visible 3×3 block.
When there are only three roles, row and column sums agree. Then

    q₁₂−q₂₁ = q₂₃−q₃₂ = q₃₁−q₁₃.

The sign of this common current equals the sign of R(q)−1. For a
Markov chain, R(q) = 1 is then equivalent to reversibility by
[detailed balance](https://arxiv.org/abs/1007.4282). Higher memory
can hide time direction beyond pairs. With an unseen fourth role
these three differences can disagree. R(q) still asks which **product**
of direct transitions is larger. It cannot say that each pair favors
the same direction.

## A sharp bound

Take successive visible starts in true order. There can be a stretch
of events of one unseen fourth role between them. The selected pair
table H gives the endpoint **roles**, before any classification errors.
It sums to one including repeats. B is the contribution of selected
indirect pairs to the same table, on the same denominator. Assume
positive direct cells and

    Hᵢⱼ − Bᵢⱼ = c qᵢⱼ sᵢⱼ,      c > 0,
    0 < sᵢⱼ ≤ 1,       1/Γ ≤ R(s) ≤ Γ,       Σ Bᵢⱼ ≤ ε.

The s are acceptance probabilities on direct pairs. Visibility can
differ even between 1→2 and 2→1. For example, Γ = 1 holds for
arbitrary row and column factors times a symmetric matrix. Bounds
on Γ and ε need external support. ε refers to sampled pairs, not
the fraction of true starts by a fourth source. In the general
model, indirect and direct pairs can have different acceptance laws.

Let m⁺ = min(H₁₂,H₂₃,H₃₁), m⁻ = min(H₂₁,H₃₂,H₁₃) and
f(m) = max(0,1−ε/m). The sharp range has endpoints

    R(H) f(m⁺) / Γ     and     Γ R(H) / f(m⁻).

A zero endpoint or an infinite one denotes a limit. All finite,
strictly positive endpoints are attainable. In particular a forward
direction is guaranteed **exactly** when R(H)(1−ε/m⁺) > Γ.
Test a reverse claim by interchanging orientations.

**Proof.** From R(q) = R(H−B)/R(s), dropping the corrections in
the reverse cells gives a lower bound. On the forward side,

    product (1−Bᵢⱼ/Hᵢⱼ) ≥ 1−sum Bᵢⱼ/Hᵢⱼ ≥ 1−ε/m⁺.

Putting all mass on one smallest forward cell attains this bound
when ε < m⁺. Otherwise approach the whole cell from below. Exchange
directions for the upper endpoint.

**Realizability.** The extreme subtraction must be possible with a
stationary sequence and just one hidden source. To see it, choose
positive factors V with the required R(V), for example by changing
only V₁₂. Write

    Zᵢ = sum_j Hᵢⱼ/Vᵢⱼ,      Qᵢⱼ = Hᵢⱼ/(Vᵢⱼ Zᵢ).

Let ν be stationary for Q. Accept each visible pair with probability
sᵢⱼ = d Vᵢⱼ Zᵢ / νᵢ, taking d small enough that none exceed one.
The selected table is H and R(s) = R(V).

To allocate δ < Hᵢⱼ of mass to an indirect route, redirect the
fraction δ/Hᵢⱼ of transition i→j through state 4, with state 4
returning to j with probability one. Keep the same acceptance for
direct and indirect pairs with these endpoints. The visible chain
is still Q and the indirect contribution is exactly δ. Starting
in the stationary law of the enlarged chain scales all direct
probabilities by a common factor relative to ν before accounting
for the redirected transition. This proves sharpness even if
acceptance does not depend on the route. Varying the one cell,
the orientation and R(V) continuously covers the interval. This
construction matches the selected pair distribution. No assumption
is made that every competing history or timestamp must match.

## The same table under different mechanisms

Use H with rows (4,4,2), (2,4,4), (4,2,4) divided by 30.
R(H) = 8. At Γ = 2 its critical indirect fraction is 1/10.
Set V₁₂ = 2 and the other entries to one. In each row of this
comparison the unselected visible return matrix has R(Q) = 4.

| Fraction of selected pairs passing through 4 | Fraction of all starts by 4 | Direct R(q) |
| ---: | ---: | ---: |
| 0 | 0 | 4 |
| 1/10 | 21/313 | 1 |
| 7/60 | 49/633 | 1/2 |

The middle world has no **direct** cycle by this measure. Its
visible sequence can still have a current through hidden routes.
[cycle.py](cycle.py) solves each stationary system and reconstructs
both the visible return matrix and the selected probabilities.

## Two different null hypotheses

A fully reversible stationary process stays reversible after hiding
one role. A visible return probability times the probability of its
initial role is a sum over paths i,4,…,4,j, including the direct
path. Every term equals the corresponding reversed path probability.
This holds without a Markov assumption. With identical acceptance by
endpoint for both routes, R(H) > Γ therefore excludes full reversibility
even if ε is unknown. The stronger direct claim can still fail.

If acceptance can differ by route, this last shortcut fails. With
four equally likely independent roles the direct mass per cell is
1/16 and the indirect mass is 1/48. Put 1/10 in cell 1→2 of B
and zero elsewhere. Accept direct pairs with probabilities
16(H−B)/5 and indirect pairs with probabilities 48B/5. Every entry
is admissible. R(s) = 2 and the same H results at the boundary.
Without a visibility limit, even three independent equally likely
roles and direct acceptance 6H suffice, with R(s) = 8.

## A reversible common input with unequal response timing

A stationary reversible common process followed by independent role
draws depending only on its current state gives a reversible role
process. Reversing the hidden path reverses the conditional product
of the emission probabilities. The restriction to the current state
matters. This is related to [time reversal with hidden states](https://arxiv.org/abs/1101.5482).

Let Z be independent fair binary inputs. At each step map the last
two inputs 00 to role 1, 01 to 2, and 10 or 11 to 3. Emit the assigned
role with probability 4/5 and either other role with probability 1/10
independently given those inputs. The previous emitted role has no
causal effect. In fact given Z at the current step, the current and
next roles are independent. Yet their joint table is

    [ 85  85   50 ]
    [ 36  36  148 ] / 800,      R = 629/90.
    [ 99  99  162 ]

The Markov chain obtained by normalizing the rows has exactly the
same pair probabilities. The two mechanisms differ on 12 of 27
triple cells. For three successive roles all equal to 1 the probabilities
are 43/1000 for the shared signal and 289/7040 for the Markov chain.
These triples distinguish these two specified alternatives. They do
not exhaust common-input explanations. A biological comparison would
need independent records of the shared condition, each source's past
behavior and the timing of the suspected response.
