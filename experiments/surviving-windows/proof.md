# Separating missed starts from the end of observation

T-4405 · [Results and replay](README.md) · [Initial plan](plan.md)

## Why the sign matters

For a fixed stationary block of n ≥ 3 true starts let S be the
number of changes and n₀,n₁ the counts. In a positive two-state
Markov chain with transition P, stationary frequencies π₀,π₁ and
other eigenvalue λ = det P = tr P−1, the probability of differing
states at lag d is 2π₀π₁(1−λ^d). Counting all unequal pairs gives

    E[S−2 n₀n₁/n] = (4π₀π₁/n) Σ_{d=2}^{n−1} (n−d)(λ^d−λ).

This is positive for λ < 0 and negative for λ > 0. Thus the
question about a [change excess](https://github.com/DenisSergeevitch/whales2human/pull/3974)
can be asked about the true stationary process even if recording
starts away from equilibrium. This formula does **not** substitute
the length of a selected retained word for n.

## What must be counted together

Take independent starts of observation with a common distribution
u of the previous hidden state. Assume a single time-homogeneous
mechanism. At each true transition i to j the observation continues
through this step with probability s_ij > 0, or ends before its
record is made. Subsequent true steps after termination are unavailable.
Write K_ij = P_ij s_ij, with K = F+D0+D1. These nonnegative
matrices specify continuing through a miss or one of two retained
labels. A missed step permits another observation. A terminated
recording does not. No reordering, false starts or false adjacency
answers. Assume I−F is invertible. Let

    R = I−F,   M_i = R⁻¹D_i,   Q = M_0+M_1.

M_i sums zero or more missed steps before the next retained mark i.
Q can be substochastic. The next retained mark sometimes never
arrives. Let r₂ = u Q² 1 > 0 where 1 is the column of ones.

Among runs reaching two recorded marks, form three joint tables.
H counts marks 1 and 2, G counts marks 1 and 2 **and** a confirmed
empty gap, and T counts marks 1 and 3. Here an empty gap means
no hidden intervening start. T gets zero contribution from runs
without a third mark. Divide all tables by the number reaching
two. We use population values in this proof.

Take U with row i equal to u M_i / r₂ and V with column j equal
to M_j 1. Inserting R before the second mark replaces M_j by D_j,
so the gap check of [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
gives the middle equation below.

    H = U V,        G = U R V,        T = U Q V.

If H is invertible so are U and V. Hence the observable matrix

    K* = I − G H⁻¹ (I−T H⁻¹) = U [ I−R(I−Q) ] U⁻¹ = U K U⁻¹.

We obtain both eigenvalues without learning the physical state basis.
K* itself need not have entries between zero and one. If H is
singular the recipe abstains. It makes no claim that other tests
are impossible in that case.

* For constant s_ij = s the larger eigenvalue of K is s and the
  other is sλ. Divide the latter by the former.
* For s_ij = a_i b_j with positive factors the determinant is
  det K = a₀a₁b₀b₁ det P. Its sign alone determines the direction.
  Independence between retention and transition is unnecessary.
  The restriction is on termination, including the point at which
  a record ends.

Only the joint tables, not individual identities, are needed.
These identities also apply to aggregate counts scaled by any common
nonzero factor. They can fail if some runs are sampled because of
their eventual length, or if the rows of the three tables represent
different mixtures of clocks, animals or conditions.

## What the records cannot test

As [@siriusfreak observes](https://github.com/DenisSergeevitch/whales2human/pull/4405#pullrequestreview-6527810871), even a complete recording
law under this model is consistent with factorized continuation.
Indeed, divide each row of K by its sum to get a positive stochastic
matrix P'. Let s' depend only on the departing state and equal that
row sum. Then K, the three continued-event matrices and the initial
distribution u stay unchanged. Each row's probability of stopping
is unchanged as well. A terminated step's destination is unobserved.
This gives the same law for every record, including the end and all
gap answers. It gives no way to verify that the original stopping
law factorized.

There is a useful sufficient test without the factorization.

    λ = tr P − 1 ≥ tr K − 1 = tr K* − 1.

Each diagonal element of K is at most the corresponding element
of P. A population trace above one forces negative expected excess
changes in a fixed stationary block of length at least three. At
equality the implication is only weak. A trace below one by itself
does not establish excess changes. Sampling error still matters.
The determinant guards below certify a direction under the stated
factorization, not this separate trace test.

## No division in the sign test

Set D = det H, A = tr(G adj H), B = tr(T adj H), C = tr(G adj T).
Let X = G H⁻¹ and Y = T H⁻¹. For two-dimensional matrices,

    tr(XY) = tr X tr Y − tr(X adj Y) = AB/D² − C/D.

The last identity uses adj Y = H adj T / D. Taking the trace and
determinant of I−X(I−Y) gives

    D² tr K  = 2D² − (A+C)D + AB
    D² det K =  D² − (A+C)D + AB + det G det(H−T).

These are homogeneous expressions of degree four. When D differs
from zero the second one's sign is decisive under separability.
[The count check](recover.py) uses these polynomials directly.

## What is lost if the tables are changed?

Each example starts with u = (1/2,1/2). Use the basis with columns
(1,1) and (1,−1). A displayed diag(r,d) represents the physical
symmetric matrix with diagonal (r+d)/2 and cross entries (r−d)/2.
For an operator with rows (v,w),(x,y), the physical entries are
[v+(−1)^j w+(−1)^i x+(−1)^(i+j)y]/2, with indices 0 and 1.
The replay verifies the entries and all joint probabilities.

**Lose only the relative denominator.** Write J = diag(1,−1/2)
and use

    F = I/5,      Q = a J,       D0+D1 = 4a J / 5.

Use the actual destination as label, so D_j retains column j of
D0+D1 and zeros out the other column. Set s = (1+4a)/5 and P = K/s.
At a = 1/4 or 3/4 this gives λ = 1/4 or −1/8 respectively. Both
have scalar survival independent of state and transition, H with
determinant −1/8 and adjacency probability 4/5. Every retained word
of length m together with any specified hidden gap counts has a
probability proportional to a^m, with a common remaining factor.
The chance of reaching m is a^m. This cancels at each length
separately. Even full gap counts, adaptive checks and arbitrarily
many **separate conditional laws** cannot distinguish the two.
Conditioning on exactly m retained marks also cancels the extra
factor 1−a. Saving the fraction reaching three among those reaching
two distinguishes them immediately. This example does not give the
observer any information about elapsed time or censored transitions.

**Lose the link between marks and adjacency.** Choose

    F = diag(1/4,g),   Q = diag(1/2,−1/8),   M_1 = [[1/4,1/32],[1/32,0]].

Use M_0 = Q−M_1, D_i = (I−F) M_i, K = F+D0+D1 and P = K/(5/8).
Take g = 0 or 1/4. The retained mark operators are the same and
each gap check pooled over its marks has probability 3/4 of yes.
The length distribution is also the same. In fact F and Q are
diagonal in this basis, so a sequence of checks **without marks**
also has the same joint law. Yet λ = −1/5 or 1/4. The full G
differs. This is a loss of information due to discarding the link,
not an assertion that every possible partial link fails.

**Keep the relative denominator but omit the third mark.** Let
s = 3/4, F = 0, P = diag(1,λ), D1 = s times the matrix with
rows (1/2,1/16),(1/16,0), and D0 = sP−D1. For λ = ±1/4
the physical entries are nonnegative. Every checked gap is empty.
H and G agree under both models and det H = 1/256. The probabilities
of reaching each length are identical. Only a product containing an
intermediate transition can use the second diagonal entry of P
while starting and ending at coordinate one. T differs.
These are examples of failures of specific reduced observation schemes.

## When termination depends on the transition

If the survival probabilities vary freely with the ordered pair,
even complete recorded trajectories including termination need not
give the sign. Use K = diag(1/2,−1/8), no misses and truthful destination
labels. Let P = diag(1,λ) at either λ = −1/4 or +1/4. In physical
coordinates choose s_ij = K_ij/P_ij. All four values are in (0,1]
in both models. Every observation law agrees, since both K and
the termination probabilities 1−K1 agree.

Here is a partial safeguard. For a positive two by two matrix L
define odds(L) = L₀₀L₁₁/(L₀₁L₁₀). Suppose an independent study bounds
odds(s) in [1/C,C], C ≥ 1. Write τ = tr K and δ = det K.
Then τ²−4δ > 0 and with z = K₀₀K₁₁ we have

    odds(P) = odds(K)/odds(s),
    odds(K) = z/(z−δ),       z ≤ τ²/4.

For δ negative this ratio increases in z, and for δ positive it
decreases. A sufficient condition for λ < 0 is

    δ < 0 and τ²/(τ²−4δ) < 1/C.

A sufficient condition for λ > 0 is

    δ > 0 and τ²/(τ²−4δ) > C.

For δ = 0 the separable case gives λ = 0. If τ exceeds one, the
entrywise constraint K ≤ P alone implies λ > 0. These statements
concern exact population quantities. Do not apply plug-in ratios
without propagating uncertainty.

The ratio bound is attained with equal diagonal entries. For
symmetric K with both its physical diagonal and cross entries
strictly below 1/2, a uniform physical P (all entries 1/2) is
feasible at odds(s) = odds(K). At the boundary the strict sign
can therefore fail. When C strictly exceeds both odds(K) and its
reciprocal, continuity allows P of either sign near uniform,
holding K fixed and setting s entrywise. This establishes tightness
on that subfamily. It does not characterize all feasible P given a
particular real recording mechanism.

## A conservative count check

Before observing the tables, fix the number n of independent runs
qualifying at the second mark. All contribute to H, including runs
whose subsequent observations terminate. Check the first gap of every
included run. Each of the 12 cell counts is a sum of n independent
zero-one indicators. The cells need **not** be independent. Place
a radius ceil(sqrt(25n/8)) in count units around each count, clipped
to [0,n]. Hoeffding's inequality and a union bound give simultaneous
coverage for the 12 expected counts of at least

    1 − 24 exp(−25/4) > 0.95.

Over this rectangle apply the displayed trace and determinant formulas
with interval addition, subtraction and multiplication. Use sign only
if both D and the determinant numerator exclude zero. Since n is a
common scaling, the chance of reporting a wrong direction is under
5% under separable survival. This is an unconditional error guarantee.
It does not condition on obtaining a decision. A singular expectation
must be covered by an abstention on the simultaneous coverage event.

The guard intentionally sacrifices precision for transparency. Feeding
the program the expected counts multiplied to integers is an algebra
check, not a way to estimate power. Do not monitor repeated looks at
the same accumulating sample with this fixed-size rule. Shared dates,
correlated recordings, pooling across regimes, selective audits or
missing adjacency answers defeat the guarantee.
