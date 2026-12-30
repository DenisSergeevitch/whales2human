# Recovering a true change rate from mean waiting times

[T-4472](https://github.com/DenisSergeevitch/whales2human/pull/4472)
· [Plan](plan.md) · [Examples and replay](README.md) · [Implementation](infer.py)

## Assumptions and units

Use the [sampling model](plan.md) throughout. The strictly positive,
invertible 2 by 2 transition matrix P acts on **true** starts. Its
stationary distribution is π. Each visit to i independently given
the chain is retained with probability d_i in (0,1]. Write D for this
diagonal matrix, M = I−D for misses and E for the 2 by 3 matrix of
conditional mark probabilities on retention. Its distinct rows are
strictly positive. A mark records left only, right only or both.
These two observers can therefore miss the same event dependently.
No other link or extra mark is allowed.

True intervals are positive, independent given the chain, independent
of marks and retention given the chain, with laws depending only on
the bounding states. Write μ_ij for their finite means. The pooled
retention fraction is C = π D 1, with 1 the column of ones. Observe
a fixed number of consecutive retained indices, starting in their
stationary law. No censoring, duration selection or alignment error.

The retained transition Q and stationary row w are

    Q = (I − P M)⁻¹ P D,     w = π D / C.

Every missed step contributes P M. The series converges because its
maximum row sum is below one. Check w Q = w using π(I−P M) = π D.
The target is the fraction of changes on **true** steps,

    σ = 2 P₀₁ P₁₀ / (P₀₁ + P₁₀) = 2π₀π₁(1−λ),    λ = det P.

Its difference from one half can have either sign even for a fixed
sign of λ. The stationary comparison to independent draws with the
same shares uses 2π₀π₁, not one half.

## 1. Recover two arrays from measurements without role labels

The triple-law identification here is the short two-role version of
the argument in [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005).
Let W = diag(w). In the three consecutive mark table, fix the middle
mark k to get the square slice

    T_k = Eᵀ W Q diag(E[:,k]) Q E.

The sum T = Σ T_k = Eᵀ W Q² E has rank two because Q and W are
invertible and E has rank two. Select two indices J making the
principal block T[J,J] invertible. This is possible by selecting
two linearly independent columns of E. With E_J their square matrix,

    T_k[J,J] T[J,J]⁻¹ = S diag(E[:,k]) S⁻¹,    S = E_Jᵀ W Q.

At least one slice has distinct eigenvalues. In its eigenbasis
all the slices give their corresponding mark probabilities in the
same state order. Only a state exchange remains. The code uses trace
identities to avoid choosing eigenvector scales.

Sum out the last mark of the same table to get L = Eᵀ W Q E.
Separately, let Z_ij be the expected elapsed time across one retained
gap times the indicator for the ordered pair of marks i and j, averaged
over all gaps. Put H_ab equal to the expected elapsed time times the
indicator of the next retained state b conditional on retained state a.
Then Z = Eᵀ W H E. This step requires both boundary marks to be
independent of timing given the endpoint states. Undo E_J on both
sides of the two restricted arrays. The results are W Q and W H.
The row sums of W Q give w. Divide each row by its share to get Q
and H. The two arrays used below are

    A = Q⁻¹ = D⁻¹(P⁻¹ − M),    B = A H A.

## 2. Which end determines the waiting time?

Let L(s)_ij = P_ij E[exp(−s time) | i,j] for a **true** step.
The same matrix for one **retained** step is

    G(s) = (I−L(s) M)⁻¹ L(s) D.

Thus G(0) = Q and G′(0) = −H. Near zero L(s) is invertible.
Differentiate G(s)⁻¹ = D⁻¹(L(s)⁻¹−M) at zero from the right,

    B = D⁻¹ P⁻¹ (P ∘ μ) P⁻¹,

where ∘ denotes entrywise multiplication. The expression includes
the last step **into** the recorded endpoint and all skipped steps.
A separate first-step recurrence in [check.py](check.py) uses

    H = (I−P M)⁻¹ (P ∘ μ) (D + M Q).

Suppose the mean is additive, μ_ij = l_i + h_j. Positivity is required
of all four means. Equivalently μ₀₀+μ₁₁ = μ₀₁+μ₁₀. Then
P ∘ μ = diag(l)P + P diag(h). Set N = D⁻¹ M. The cancellation gives

    B_ij = (A + N)_ij μ_ji.

Note the **transpose**. If the mean depends only on the originating
state, its value at j is B_ij/A_ij for i different from j. If it
depends only on the destination, its value at i is that ratio.
The denominators are nonzero by strict positivity of P and its full
rank. In either case all four means are recovered given the direction.
Write the two diagonal means as x and y. With x₀ = x and x₁ = y,

    1/d_i = 1 + B_ii/x_i − A_ii,     P = (D A + M)⁻¹.

Reject a candidate with a nonpositive mean, retention outside (0,1]
or invalid transition matrix. These checks are also sufficient to
reproduce the selected measurements. The candidate P reproduces Q,
its stationary retained share is the unique w of Q, and the formula
for B reconstructs H. Positive holding times with those means always
exist. This sufficiency concerns means, not an arbitrary observed
distribution of all times.

## 3. Unknown direction and the role of pooled coverage

Write

    A = [ 1+a    −a  ]      u = B₀₁/(−a),   v = B₁₀/(−b),
        [  −b   1+b  ]      U = B₀₀/a,     V = B₁₁/b.

Both a,b are positive if λ > 0 and below −1 if λ < 0.
Indeed a = P₀₁/(λ d₀), b = P₁₀/(λ d₁), and in the negative
case P₀₁ > −λ and P₁₀ > −λ by positivity of both diagonals.
Let c = w₀ a = w₁ b = ab/(a+b), using w A = w.
Use the two auxiliary numbers

    r₀ = 1 + 1/(a d₀),     r₁ = 1 + 1/(b d₁).

If λ > 0 both exceed 1. If λ < 0 both lie strictly between
0 and 1 because a d₀ = P₀₁/λ and b d₁ = P₁₀/λ are below −1.
In particular U = r₀ x and V = r₁ y are positive.

Their sum R and product h determine the rate,

    R = r₀+r₁ = 2 + 1/(c C),     h = r₀ r₁,
    λ = 1/(1+a d₀+b d₁) = (h−R+1)/(h−1),
    σ = 2 c C λ = 2/(R−2) − 2/(h−1).

The first equality uses w₀/d₀ + w₁/d₁ = 1/C. For the rate,
π₀ P₀₁ = w₀ C λ a. None of the displayed denominators vanish
under the hypotheses.

With unknown direction but one-end means, (x,y) is either (v,u)
or (u,v). There are at most two answers. Their products h = UV/(uv)
agree. If pooled coverage is known, R is fixed as well and the two
rates coincide even if both assignments of means are feasible.

Allowing additive means leaves x+y = s₀ = u+v. With known C the
remaining equation U/x + V/(s₀−x) = R is quadratic,

    x² − (s₀ + (U−V)/R)x + U s₀/R = 0.

Test both roots by the earlier feasibility conditions. There can be
two distinct rates even with identical complete marked time laws,
as the [construction](separation.md) demonstrates. Without C one
can instead test every x in (0,s₀) by the same formulas. Additivity
is a restriction. No inversion for arbitrary four means is asserted.

## 4. The sharp limit on the gap between answers

**Marked order and C fix R.** The expressions for λ and σ in terms
of R and the still unknown h require no timing assumption. At fixed R, σ is strictly increasing
in h on the allowed side of 1. By h ≤ R²/4 its maximum is at most
2/(R+2).

* R > 2 gives σ < 1/2, so the separation is below 1/2.
* 1 ≤ R < 2 gives σ ≤ 2/3 and σ > 0.
* 0 < R < 1 gives σ > 2(1−R)/(2−R) by h > 0. Subtracting this
  lower bound from 2/(R+2) yields 2R²/(4−R²) < 2/3.

Thus any two compatible rates differ by **strictly less than 2/3**.
The [examples and limiting family](separation.md) at C = 1/2
approach this value with positive retentions and identical laws of
all recorded marks and durations. Requiring additive means and full
timing information does not improve the uniform bound. This is a
supremum across observation laws. A particular measured law may
give much narrower limits or a unique answer.
