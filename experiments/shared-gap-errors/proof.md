# Why all three resource limits are sharp

T-4281 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

[Question and notation](README.md) · [Plan](plan.md) · [Arithmetic checks](checks.md)

## Which result about exact checks is used?

A window is sampled in stationary **retained** positions in one
regime. At each true transition let F, D₀, D₁ give joint probabilities
of the next state with, respectively, a miss, mark 0 or mark 1. Their
sum P is an irreducible two-state transition matrix. Require eventual
registration from both states and a unique stationary retained law w.
Conditional on the current state the next transition and mark have
this law independently of the earlier past. There are no extra
marks or ordering errors. Put

    R = I − F,   Mₓ = R⁻¹Dₓ,   M = M₁,   Q = M₀ + M₁,
    h = w M² 1 − (w M 1)²,    λ = tr(P) − 1.

A regime is visible if h ≠ 0. Only count λ values carried by visible
regimes of positive total probability. More precisely, the pushforward
of the window law restricted to h ≠ 0 is supported on at most r
points, r ≥ 2. There is no bound on the number of regimes with
one value. Neutral λ = 0 counts toward r.

An exact inspection of a gap records the event A that the retained
marks on its two sides are consecutive in true time. All inspections
refer to **internal** gaps. This gives operator Dₓ = R Mₓ at the
mark following a yes, Mₓ − Dₓ following a no, and Mₓ if uninspected.
The first mark uses Mₓ. Hidden states can be summed out by multiplying
the matrices, starting with w and ending with the ones column.

I use two results of
[the exact inspection proof](https://github.com/weals-theater/whales2human/blob/994e9e647f1cae613c6b1eaf9c7b3f31e1d76966/experiments/regime-audits/sharp.md).
Write n = 2r−1.

1. With n distinct checks per window and N = 3n+5 marks, the exact
   probabilities identify the visible support. The construction uses
   linear combinations of scored words with up to n inserted R factors
   to give moments 0 through n of 1−λ. Their measure is positive
   exactly on the visible levels. Its Hankel pencil recovers them.
2. With N = 3n+4 there are two finite mixtures having identical
   word and answer probabilities through n distinct checks. One has
   both signs, the other only positive λ. Importantly, these mixtures
   can be taken in **any sufficiently small open box** about the
   center in that proof, excluding zero visibility. In original
   coordinates the center has all entries of F equal to 1/8,
   both D matrices equal to 3/16 entrywise and both M matrices
   equal to 1/4 entrywise. The proof uses separation as the λ grid
   shrinks to zero, on any such fixed box. It does not require the
   whole original domain.

Below the first result supplies the last step of sufficiency.
Only the lower bound on length uses the second. The two obstructions
on review counts work on their own.

## How to get the information of n exact inspections

Let e satisfy 0 < e < 1/2. For each gap g let U_g be the probability
that a review says yes. It lies in [0,e] if A_g = 0 and [1−e,1]
if A_g = 1. Over the whole population of windows and positions,
there are at most K rates, K ≥ 2. Conditional on the entire hidden
history, observed marks and rate vector, all answers are independent
with those rates. Dependence of rates across gaps is unrestricted.
The hypothesis is on the rates themselves, not just average accuracy.

Allocate some independent windows to calibration. Choose one gap
uniformly and get L = 2K−1 answers there. The probability of j
initial yes answers gives μ_j = E[U^j], with μ₀ = 1. The random
position has nonzero probability at every internal gap. Thus every
rate used with positive probability anywhere is represented. This
is the classical grouped-sample problem
([Vandermeulen and Scott](https://arxiv.org/abs/1502.06644)).
Here is the finite Bernoulli argument.

The matrix (μ_{i+j}) for i,j = 0,…,K−1 has rank d equal to the
number of occupied rates by its Vandermonde factorization with
positive weights. Its leading d-square block is invertible. Solve

    Σ_{j=0}^{d−1} c_j μ_{i+j} = −μ_{i+d},     i = 0,…,d−1.

Then x^d + Σ c_j x^j vanishes at all rates, again by the
invertible Vandermonde system. Take its distinct roots. Only
μ₀ through μ_{2d−1} are needed after determining d. Coincident
rates are a single root. With one occupied side all flags are
constant. The threshold 1/2 is sufficient even without the
numerical value of e.

On these d points interpolate p(x) equal to 1 above 1/2, 0 below.
Its degree is at most d−1. For a requested yes on another window
replace x^j by the product of the first j answers on that gap, with
empty product one. Call the resulting signed score Z. Use 1−Z for
a requested no. Conditional on the history and rates, E[Z] = A.
Taking products over distinct gaps gives exactly the desired joint
flag indicator in conditional expectation, even if difficulties
are perfectly correlated. Multiply by a mark-word indicator and
average. This recovers each probability required by the first
exact result. Separate arms with positive probabilities suffice
for the finite collection of gap choices. Do not select an arm
after looking at its answers.

At most B = (K−1)n answers are needed per window. Indeed L ≤ B
since n ≥ 3 and K ≥ 2. The largest single-gap allocation is L.
Calibration and scoring occur on separate windows. No window
needs L plus B. This is a population argument using exact moments,
with no plug-in unbiasedness assertion.

## A device for making a gap uninformative until its (K−1)st review

Fix distinct 0 < x₁ < … < x_{K−1} < e < 1−e < x_K < 1. Define

    b_i = 1 / ∏_{j≠i}(x_i−x_j),      d_i = b_i / b_K.

Lagrange interpolation of x^j and comparison of the highest
coefficient gives Σ b_i x_i^j = 0 for 0 ≤ j < K−1 and 1 for
j = K−1. In particular d_K = 1 and Σ d_i = 0. For a chosen
0 < p₀ < 1 let w_K = p₀ and w_i = (1−p₀)/(K−1) otherwise. Use

    w_i(p) = w_i + (p−p₀)d_i.

These are probabilities whenever |p−p₀| < min_i w_i/|d_i|.
Their last mass is p. For a gap with conditional adjacency
probability p, use x_K if adjacent. Otherwise sample x_i, i < K,
with probability w_i(p)/(1−p). This realizes the rates while
respecting the error constraint. Conditional here refers to a
specified context **before** learning the adjacency.

The probability of any ordered answer word with a yes and b no
counts (including the empty word) in that context is

    f(p) = Σ w_i(p) x_i^a (1−x_i)^b.

This is affine in p and **constant** if a+b < K−1. For K−1 yes
answers its slope is 1/b_K ≠ 0. No binomial coefficient is needed
for an ordered word.

## Total number of answers, even with arbitrarily long windows

Use a symmetric retained chain Q with second eigenvalue q = −1/2.
At each true transition miss and stay with probability 1−t,
otherwise move by Q and label the new state perfectly. Equivalently

    F = (1−t)I,   Dₓ = t Q Eₓ,   P = (1−t)I + t Q,

where Eₓ selects column x. Then λ = 1−3t/2 and h = q/4 ≠ 0.
The stationary marked word has law Q independent of t. Conditional
on a regime the exact gap flags are independent Bernoulli(t)
independent of this word. Use the preceding construction with
p = t, p₀ = 2/3 independently on the gaps.

Take n+1 levels λ_i = (2i−1)δ, i = 0,…,n, with δ > 0 sufficiently
small that all required t are in the allowed neighborhood. Use
even i for one population and odd i for the other. Within a parity
give i mass binom(n,i) / 2^(n−1). Both populations have r distinct
visible levels. Only the even population has a negative level and
it also has positive levels.

For a fixed transcript the likelihood given the regime is a
constant word probability times the product of the f(t) over gaps.
A degree costs at least K−1 answers on one gap. Fewer than B
answers give degree ≤ n−1 in λ. The two mixtures agree on every
such polynomial by the nth finite difference on equally spaced
points. With B answers, ask for K−1 yes answers on each of n
distinct gaps. The product has degree exactly n and the difference
is nonzero. This also supplies a checkable witness for the threshold.

For an adaptive policy condition on the external random seed and
the entire observed word. Any consistent transcript of the policy
fixes one ordered answer word on each visited gap. Its probability
is exactly the probability of those answers at those positions,
with no additional dependence on the regime. Summing over
transcripts or random seeds preserves equality. The same argument
applies to the next two lower bounds.

## Why so many reviews of a *single* gap?

Choose 2K ordered rates. Fix the first 2K−2 distinct in (0,e).
Place the last two in (1−e,1), at y and y+τ. Apply the same
barycentric formula b on all 2K nodes. Positive and negative
parts have equal mass. Normalize them separately, using absolute
weights. Each law uses K nodes. The laws agree through degree
2K−2 and differ in degree 2K−1.

Each has exactly one high node. Write t₋ < t₊ for the two high
masses. They are unequal since the product of distances to the
low nodes is strictly larger for y+τ than for y, the remaining
distance being τ and the normalizations equal. As τ decreases
to zero both high weights diverge before normalization, while
all low weights remain bounded. Choose τ small enough that
1/2 < t₋ < t₊ < 1.

Realize either law by the preceding miss-and-stay chain with
t equal to its high mass, using that law conditional on the
flag, independently at each gap. In **both** populations use
the same two retained chains equally often. Take their second
eigenvalues to be

    q₁ = 1 − 1/s₁,   s₁ = (t₋ + t₊)/2,
    q₂ = 1 − 1/s₂,   s₂ = (1 + t₊)/2.

Both q values are strictly between −1 and 0, so both symmetric
chains are valid and visible. The true eigenvalues are 1−t/s_j.
At t₋ both are positive. At t₊ they have opposite signs.
Each world has at most r levels since r ≥ 2. Given the chain,
marks have the same law in both worlds and are independent of
the review transcripts. Up to 2K−2 answers on each gap give
identical laws however many gaps are visited. One extra review
on a single gap distinguishes the pair in population probabilities.

For any finite cap and any positive e < 1/2 we can choose K
large enough for this obstruction. Allowing an unrestricted
rate distribution therefore leaves no universally sufficient
finite budget. This is a uniform statement. It does not imply
that every observed law is ambiguous.

## Why the length lower bound survives reviews

The total budget B can exceed n, so simply invoking the old length
bound would leave a hole. Reduce **all** review transcripts on a
particular family to linear combinations of exact-check probabilities
using at most n distinct gaps. The coefficients must be common to
all regimes in the two competing populations.

Use the open box of the second exact result. Given a retained
transition from hidden state i to hidden state j with mark x, the
probability of adjacency on this gap is

    p = Dₓ(i,j) / Mₓ(i,j).

The endpoint states are those at the retained instants, before and
after the whole possibly missed run. At the center p = 3/4 for
all eight choices. Use the same K nodes, w and d of the affine
construction with p₀ = 3/4 for every choice and every regime.
Shrink the box so each denominator stays positive and each ratio
lies in the allowed neighborhood. The previous length proof still
applies because that neighborhood is open. The central regime need
not itself be visible.

Conditional on the retained states and marks in one regime, the
intervening runs factor by the Markov property. In particular
the flags are independent with the respective probabilities p.
Generate rates independently given these contexts and flags by
the specified construction. This is one permitted channel, even
though the upper bound allows dependence. For the answer word
at this gap write f(p) = α + β p, where **α and β depend only
on the answer word and the common construction**. After summing
over the flag and rate its operator is entrywise

    Mₓ(i,j) f(p) = α Mₓ(i,j) + β Dₓ(i,j).

When fewer than K−1 answers were requested, β = 0. With B
answers in total, at most n positions have a nonzero β.
Expanding the product of these sums gives a linear combination
of exact probabilities with at most n positive inspections.
Signed coefficients are harmless. Thus the two exact mixtures
on 3n+4 marks still agree on **every** permitted review transcript
and disagree on the signs. The construction is local on retained
transitions, so taking shorter windows preserves the obstruction.
This compression is a property of the constructed adverse channel
only. A different permitted channel could encode a distant flag
in a single review. The true adjacency flags need not be independent
after summing out states, marks or regimes.
Nothing here excludes trading additional reviews for shorter
windows when K > 2.

## Scope of the sharpness claim

* The three lower bounds use different examples. The shortest
  window result allows arbitrarily many regimes at the same λ.
  The two review lower bounds already work with at most r regimes.
* All three are worst-case statements. A calibrated channel,
  fixed difficulty independent of context, or a lower bound
  on distance from neutrality changes the problem. The
  construction allows λ arbitrarily close to zero.
* A joint row of perfect checks and a set of independently
  collected **marginal frequencies** answer different questions.
  At the total-budget obstruction every single-gap experiment
  agrees between the worlds even with unlimited repeats there.
  For several gaps at least some questions must refer to the
  same window.
* For K = 2 and r = 2 the answer is three reviews total,
  three permitted on one gap, 14 retained marks. With e = 0,
  outside the stated problem, one review is an exact inspection.
  The extra cost of unknown shared difficulty can persist for
  every strictly positive e.
