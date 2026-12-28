# Which sign can survive the recording process?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

## The target before recording

Use the [model and notation](plan.md) fixed in advance. Condition on
one regime. Write π for the stationary row of P. The binary chain has
lag-h change probability

    p_h = 2 π₀ π₁ (1−λ^h),   λ = 1−P₀₁−P₁₀.

Indeed, iterating the one-step recursion for the probability of state 1
multiplies its displacement from π₁ by λ each time. In a **fixed
unselected block** of n true starts let a,b be its state counts and s
its number of changes at lag one. The product ab counts unequal
unordered pairs at every lag. Thus the expected score of
[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974) is

    E(s−2ab/n) = (2/n) Σ_{h=1}^{n−1} (n−h) (p₁−p_h)
               = (4π₀π₁/n) Σ (n−h) (λ^h−λ).

At n=1 or 2 this is zero. At n≥3 it has the sign of −λ. Every term
has that weak sign, strictly at h=2 for λ≠0, including λ=−1.
This argument from [#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031)
agrees with enumeration of every true path for lengths 1 to 9 in
the four [example](example.txt) components. A duration cut, a block
selected after detecting a switch, a fixed number of **recorded**
starts or conditioning on the counts changes that estimand.

## Move the check to the observed side

The matrices F and D_x include transition probabilities. They sum
to P over all mutually exclusive outcomes. Let 1 denote a column
of ones. Eventual recording gives the convergent waiting sum

    M_x = Σ_{t≥0} F^t D_x = R⁻¹D_x,    R = I−F,    Q = Σ_x M_x.

The probability of marks x₁ through x_m at stationary retained
positions is w M_{x₁} ... M_{x_m} 1. For the gap **before** x_i
insert R immediately before M_{x_i} to select adjacency. Insert F
instead to require at least one miss. This works because R M_x=D_x
and F M_x=M_x−D_x. These are joint probabilities, never probabilities
conditional on a particular answer. The device histories can be
dependent within a true transition and the probability of an error
can depend on both true states. Order, absence of extras and correct
matching of retained starts are essential.

Fix a binary score X of the full observed mark. Put M=Σ_x X(x) M_x.
The matrix of the signed observation X₁−X₂ on two successive marks is
C=M Q−Q M. Use the eigenbasis of Q whose first column is 1 and
whose second is killed by w. This exists because the other eigenvalue
q is different from 1 by the uniqueness assumption, even when q=0.
In this basis write

    Q = diag(1,q),      M = [ u   v ],       C = (1−q) [ 0   −v ].
                            [ t   z ]                  [ t    0 ]

Hence U=C²=k I where

    k = −(1−q)² vt = −(1−q)² [ w M M 1 − (w M 1)² ].

In particular, the sign of k is not prescribed. Also

    P = F+R Q = I−R(I−Q),     λ = 1−(1−q) R₂₂

using the bottom-right coordinate in this basis. Since P1=1, P
is upper triangular here. Two useful orders of multiplication give

    V = U−C(I−Q)R C = C F C + C Q R C,     V 1 = k λ 1,
    L = U−C R(I−Q) C = C F C + C R Q C,     w L = k λ w.

For V the matrix between the two Cs is lower triangular with
diagonal (1,λ). For L it is P. Each C exchanges the two coordinates,
so the diagonals become (kλ,k). Apply V from the right and L from
the left. The other eigenvector equations need not hold.

## From a window to two signs

For any positive integer r and j from 0 to 2r−1 we therefore have

    w U^(2r−j) V^j 1 = w L^j U^(2r−j) 1 = k^(2r) λ^j.

Each block consumes four or five retained marks. It needs at most
one exact check. The maximum length is 10r−1. See the [event
expansion](events.md) and [implementation](adaptive.md). Preserve
every original denominator. A mark-only screen can suppress a
provably zero contribution, but discarding such windows changes
the experiment. Keep the regime and the marks coupled across all
blocks. Averaging over the original sampling law of regimes yields
the moments m_j of a **positive** measure μ on [−1,1], whose mass
on any set B is E[k^(2r) 1{λ in B}]. Weights describe visibility in
this experiment. They need not reflect time, frequency of regimes,
actual numbers of missed starts or the average sign of a raw list.

Let H and G have entries m_{a+b} and m_{a+b+1}, respectively,
for a,b from 0 to r−1. A coefficient vector for polynomial p gives

    pᵀ H p = ∫ p(x)² dμ(x),     pᵀ G p = ∫ x p(x)² dμ(x).

Opposite strict signs for two G forms certify both signs of λ on
visible mass for **any** mixing law. For d≤r distinct visible values
the evaluation map onto their d coordinates is surjective by polynomial
interpolation. H has rank d. G has exactly one positive direction per
distinct positive value and one negative direction per distinct negative
value, counting inertia. Zero contributes neither. In fact the sign
test alone needs at most r distinct **nonzero** values, even with zero
also present. This explains why adding zero to two values does not
destroy the two-sign test. With r=2 indefiniteness is equivalent to
m₁ m₃−m₂² < 0. For more levels a nonnegative determinant is
inconclusive. See the explicit [three-level ambiguity](events.md).

Under the bound d≤r the leading d by d block of H is positive definite
unless d=0, in which case abstain. Solve for coefficients c₀,...,c_{d−1}
of a monic polynomial of degree d by setting

    Σ_{b=0}^{d−1} m_{a+b} c_b = −m_{a+d},    a=0,...,d−1.

The resulting polynomial vanishes at all support points by the
invertible Vandermonde system for its mass-weighted evaluations.
These are exactly its roots. This argument uses exact population
moments. Near zeros, small weights and nearby roots make rank and
root estimation unstable. Never estimate the number of regimes by
reading the rank of an empirical matrix without an error analysis.

The moment step uses standard finite-support inversion. See
[Potts and Tasche on Prony methods](https://www-user.tu-chemnitz.de/~potts/paper/LAA_Prony.pdf).
There is a related 2r−1 threshold for groups of conditionally
independent draws in [Vandermeulen and Scott](https://arxiv.org/abs/1502.06644).
Here the observed ordered marks and answers are dependent within
a window. The signed operators and the [matching lower bound](events.md)
are needed to justify the threshold for **gap checks** in this model.

## What if the binary score misses the signal?

For a finite alphabet, one can cover every regime visible with any
binary mask. Take all singleton and two-category masks. The two
off-diagonal coordinates v and t are additive across categories. If
both are nonzero somewhere in a mask, either one category already has
both, or there is a category with v≠0 and another with t≠0, each
with the other coordinate zero. Their union works. Prespecify a
common finite list of masks. Assign one randomly with fixed positive
probabilities independent of regimes in each window and pool without
selection. The new weight is the average of their even powers of k.
It is positive exactly on the union of their visible sets. The audit
budget per window is unchanged. The bound on distinct λ values has to
hold on that union. Power can fall substantially.

A failure of visibility need not mean that the observations look
uninformative. Consider perfectly labeled retained states, uniform Q
and M_x with both rows equal to half of the unit row for x. Let the
miss row sums be f₀=7/20 and f₁=3/20. On row i put (f_i+λ)/2 on
the diagonal of F and (f_i−λ)/2 off it, for λ=±1/8. Then D_x has
row i equal to (1−f_i) times row i of M_x, independently of λ.
P has diagonal (1+λ)/2 and off-diagonal (1−λ)/2. Everything is
nonnegative, eventual recording holds, and all mark scores have k=0.
Given retained state i the next retained label is uniform, with a
nonadjacency chance f_i independent of that next label. Thus even a
complete list of gap answers shows dependence on the preceding label
yet has exactly the same law for both signs. A mixture is equally
possible. Extra assumptions or measurements would be necessary here.
