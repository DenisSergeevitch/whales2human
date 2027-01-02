# One unobserved pair can hide the sign

[T-4496](README.md) · [Design](plan.md) · [Exact check](replay.py)

## Experiment

Use the two roles, primary miss F and mark operators D₀,D₁ of the
[plan](plan.md#model-and-prediction). All three matrices have strictly
positive entries. Let P = F + D₀ + D₁ be row stochastic. Each true
transition ij produces one of those three outcomes. At each miss,
search k detects it with probability aᵢⱼₖ in (0,1). It also has one
independent opportunity for a false alarm per *gap* with probability
pₖ in [0,1). A find means either kind or both. All draws are
conditionally independent given the true path and primary outcomes.
Write bₖ = 1/(1−pₖ), eᵢⱼₖ = bₖ(1−aᵢⱼₖ). For a set S of searches,

    F_S(i,j) = F(i,j) ∏_{k in S} (1−aᵢⱼₖ)
    B_S = ∏_{k in S} bₖ
    T_S(x) = [B_S(I−F_S)]⁻¹ Dₓ .

Starting at a retained role, T gives joint probabilities for silence
of all S, next recorded mark x and its true role, summing over any
number of misses. This is a geometric series including zero misses.
Let R = I−F and Mₓ = T_∅(x) = R⁻¹Dₓ. Start at a stationary retained
event, so the first mark x has joint row w Mₓ, where w is stationary
for Q = M₀ + M₁. Do not select first marks using known history or
the clock. For exact find patterns multiply the corresponding
inclusion-exclusion operators between successive marks. For example
A positive with B quiet uses T_B(x)−T_AB(x).

Our target compares a true block of n starts with uniform permutations
of that block. For n ≥ 3 and stationary P its expected sign is
−sign(det P). Indeed, at separation j the change probability is
2π₀π₁(1−λʲ), λ = det P and π stationary for P. The shuffled mean per
edge averages these probabilities with weights proportional to n−j,
j = 1,…,n−1. All powers with j ≥ 2 are strictly on the same side of
λ for 0 < |λ| < 1. At zero there is equality. This is the
[true-step part of the bridge](https://github.com/weals-theater/whales2human/blob/c2b084dc6dcf3ee65ab4e3d52927753fef3f0b2d/experiments/gap-alarms/bridge/README.md).

## Vary a single false alarm rate

Suppose only AB and AC can be assigned, once per gap.
At diagonal i let f = Fᵢᵢ, eₖ = eᵢᵢₖ. Divide each diagonal entry
of B_S(I−F_S) by its empty-set value 1−f. Denote the result by m_S.
Then

    mₖ = (bₖ−f eₖ)/(1−f)
    cⱼₖ = mⱼ mₖ − mⱼₖ = (mⱼ−bⱼ)(mₖ−bₖ)/f .

Change b_A to t = b_A + δ, keeping b_B,b_C fixed. Apply the
following transformation to both rows, with their own f and m,

    f′ = f (m_A−t)/(m_A−b_A)
    Lᵢ = (1−f′)/(1−f) = 1 + δ/(b_A aᵢᵢA)
    F′ᵢᵢ = f′,     F′ᵢⱼ = Lᵢ Fᵢⱼ for j ≠ i
    D′ₓ(i,j) = Lᵢ Dₓ(i,j)
    e′ᵢᵢₖ = mₖ − (mₖ−b′ₖ)/f′ .

Keep off-diagonal e's fixed. Recover sensitivities from 1−e′/b′.
For A the diagonal e's stay fixed too. Thus all three mₖ and
both c_AB,c_AC stay fixed. Off-diagonal entries of B_S(I−F_S)
are just −Fᵢⱼ times the product of the corresponding e's.
Consequently, writing L for the diagonal matrix of row factors,

    B′_S(I−F′_S) = L B_S(I−F_S)
    T′_S(x) = T_S(x) for S = ∅, A, B, C, AB, AC.

Row sums of P′ are one since P′ = I−L(I−P). The empty subset fixes
Mₓ, Q and the starting rows. All exact response operators for the
two pairs agree. The complete joint laws agree for **every** length.
By conditioning on recorded histories this includes adaptive pair
choices and stopping rules based only on that history and external
randomization. It excludes going back to ask C after AB on the same
gap, knowing the observation duration or having external role labels.

Yet

    det P′ = det P − δ[P₀₁/(b_A a₀₀A) + P₁₀/(b_A a₁₁A)] .

Any interior model with det P = 0 has admissible small shifts in
both directions. Fix two such shifts. By strict inequalities and
continuity the sign ambiguity persists in an open neighborhood
of the original parameters, including points with nonzero determinant.
This does not mean that every two-pair observation is ambiguous.

## How far can the perturbation go?

This interval is exact for this family. Require t ≥ 1 and
t > maxᵢⱼ eᵢⱼA. These conditions ensure A has valid probabilities
and all Lᵢ are positive, hence f′ < 1. For k = B,C, the diagonal
condition 0 < e′ₖ < bₖ reduces to f′ > (mₖ−bₖ)/mₖ. Thus also
require for each i and k = B,C

    δ < b_A aᵢᵢA f (1−aᵢᵢₖ)/(1−f + f aᵢᵢₖ).

These bounds ensure f′ > 0. Off-diagonal sensitivities for B and C
are unchanged. Nothing else is required.

## What breaks the equivalence?

* A known false alarm rate for A pins t within this family.
  Measuring either other false alarm rate alone has no effect.
* At BC, c_BC increases strictly as f′ decreases, while m_B,m_C are
  fixed. Thus K = L⁻¹ B_BC(I−F′_BC) has fixed off-diagonals and
  strictly decreasing diagonals. Its inverse is strictly positive
  by the geometric series. For two ordered shifts, the identity
  K₂⁻¹−K₁⁻¹ = K₂⁻¹(K₁−K₂)K₁⁻¹ makes the increase entrywise strict.
  The BC silence operators are K⁻¹Dₓ. Even their scalar probability
  of both searches being quiet identifies t in this family.
* An independently measured fraction of *all* starts recorded by
  the primary system would also work within this family. If π is
  stationary for P, the new stationary row is πL⁻¹ divided by
  πL⁻¹1. The retained fraction changes from r = πR1 to r/(πL⁻¹1),
  strictly increasing. A fixed number of retained marks supplies no
  such denominator. This observation was made after the initial test.

These arguments alone do not rule out other equivalences. For a
sufficient recovery test with all three pairs see [recovery](recovery.md).
