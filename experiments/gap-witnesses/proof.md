# T-4094 · Recovering a missed-step operator

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

[Question and checks](README.md) · [Examples that defeat recovery](failures.md) ·
[Additional designs](controls.md) · [Sources](../../SOURCES.md#s4094m-gap-checks)

## A gap is a random number of trials

Consider chronological coda starts. There are K true roles, possibly
different from any assigned labels. At each step the true Markov chain
makes a transition i→j. Write F(i,j) for the joint probability of that
transition and a miss by the original list, conditional on i. Similarly
D_x(i,j) includes registration with mark x. Thus

    P = F + Σ D_x,    R = I − F,    M_x = R⁻¹ D_x,    Q = Σ M_x.

The original list can combine multiple detectors with arbitrary joint
errors **at a step**. Assume irreducibility of P, independent draws
between steps conditional on the role path, no spurious list entries,
correct grouping and chronological order, and eventual registration
from each role. Then the spectral radius of F is below one and the
sum over missed steps is R⁻¹. Use the stationary retained law, with
row w satisfying w Q = w. These are assumptions from the
[perfect-adjacency analysis](https://github.com/DenisSergeevitch/whales2human/pull/4031).

Between two consecutive retained starts, each additional channel reports
one bit. Did it find **any** intervening start? A channel is tested only
on missed starts. It cannot count the endpoints, reflections, unrelated
noise or starts outside this gap. It can miss all the intervening starts.
The checks have no effect on future observation. A missing check must
not be coded as an empty gap.

Write E_S for the joint transition matrix on missed starts found by
at least one of the channels in S. It obeys 0 ≤ E_S ≤ F entrywise.
Conditionally on the missed steps and their transitions, the extra
channel draws are independent across steps. Dependence **within**
a missed step is allowed for now. If no channel in S found anything,
the transfer from the earlier to the next recorded event uses

    Σ_{k≥0} (F−E_S)^k D_y = (R + E_S)⁻¹ R M_y.

For k=0 the term is D_y even when the channels are poor. This is the
case of genuine adjacency. Conditional independence on each missed step
does not generally imply independent gap answers among nonempty gaps.
A gap with many missed starts makes both channels more likely to fire.

## Tables measured on the same population

Select K earlier marks and K later marks giving a nonsingular consecutive
pair table G. The two sets may differ. Use exactly the same rows and
columns throughout. For earlier mark x and later mark y, J uses x and y
two retained steps apart, summing over **all** middle marks. N_S is the
consecutive pair probability **and** no channel in S found anything in
between. Do not divide by the number of no-find gaps. Use all gaps in
the sampling frame, including those for which a channel found something.
For checked subsamples the target is still the representative population
probability. Keep track of selection and nonresponse.

Put rows w M_x in U and columns M_y 1 in V. Then

    G = U V,        J = U Q V,        N_S = U (R + E_S)⁻¹ R V.

Both U and V are nonsingular. So is N_S because F−E_S is nonnegative
and bounded above by F. A superscript * below means the same similarity
change V⁻¹(·)V, with no assumption that the starred entries are positive.
The observable inverses give

    Q* = G⁻¹ J,     L_S = N_S⁻¹ G − I = (R⁻¹ E_S)*.

The second equality removes the random number of missed starts.
It is essential that both endpoints stay linked to each answer.
For two channels A and B the overlap operator is

    C = L_A + L_B − L_{A∪B} = (R⁻¹ E_both)*.

E_both counts a missed step found by both channels on **that same
step**. Two positive gap bits can come from different steps. Forming
the intersection of positive gap bits would miss this distinction.

## One channel with constant sensitivity suffices

Suppose A independently finds each missed step with probability a > 0
regardless of the transition. B can have arbitrary sensitivities b_ij
and must find something with positive probability. Require conditional
independence between channels on that missed transition. Then E_A = a F
and E_both = a E_B. Therefore

    C = a L_B,      H = L_A/a = (R⁻¹ F)*,
    R* = (I+H)⁻¹,   P* = R* (H+Q*),   adjacency = G R*.

At least one entry of L_B is nonzero. Its ratio with the corresponding
entry of C identifies a, even if L_B has rank one. The implementation
chooses the largest absolute denominator and checks every other entry.
It also checks feasibility of the observable cells, a in (0,1] and that
the inferred adjacency table lies between zero and N_{A∪B} entrywise.
These are necessary checks. They do not prove existence of a hidden model
or validate the observation mechanism. If the design guarantees **at
least one** constant channel without specifying which, try both. When
both proportionality tests hold, L_A and L_B are proportional and both
recover the same H.

This recovers the missed-step operator in observable coordinates for
any specified K at full rank. For example, the joint endpoint table
with exactly k missed starts is G (I−R*)^k R*. One need not assign
a particular k to any observed gap. No estimate of the number of
latent roles follows from these equations.

## What the sign means for two roles

Let p=P(1,2), q=P(2,1) and π denote the true stationary shares.
The second eigenvalue λ = 1−p−q satisfies

    Pr(change) = 2 p q/(p+q) = 2 π₁π₂ (1−λ),
    λ = tr(P*)−1 = det(H+Q*) / det(I+H).

Thus λ < 0 means more changes than independent draws with the same
true shares. Stationarity refers to the process of true starts for
this comparison. A sign alone does not give the true shares, the
absolute change rate or evidence of a response. See the
[role check](https://github.com/DenisSergeevitch/whales2human/pull/4051).
For a particular observed list use the
[finite correction test](https://github.com/DenisSergeevitch/whales2human/pull/3974)
to ask how many repairs could reverse its within-block shuffle score.
It answers a different question. Neither procedure repairs dependence
of observation errors across steps, lost order, uncertain temporal
boundaries or extra entries by itself.
