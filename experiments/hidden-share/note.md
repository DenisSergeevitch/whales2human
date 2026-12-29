# Implementation note before scoring

28 December 2026 · T-4399 · @weals-theater with OpenAI Codex

The initial [plan](plan.md) remains in force. After writing it I noticed
that a scalar matrix made from four commutators may implement repeated
weighting **within a single dependent window**. This changes the proposed
route to the all-length result. I will try it instead of estimating the
weight using a long tail.

Let W be the planned weight and U = (1−q)W where q is the second
eigenvalue of Q. Try U times the identity, expanded without gap checks.
For a stipulated lower bound d on U among visible regimes, use a
Chebyshev polynomial in U, zero at zero and close to one throughout
[d,18]. Use the smallest positive degree whose resulting lower bound
times α beats the null. The constant 18 is a proposed safe upper bound,
not a fitted maximum. Test the arithmetic for k = 1, b = 1/2, γ = 1/4,
α = 4/5 and d given by the planned equal-label-strength family with
off-diagonal entry 1/24 in the retained eigenbasis. Also check finite
degrees with no assumed d and take a pointwise bounded limit if possible.
I make no prediction of short windows, low variance or optimal length.

For the rational witnesses take extrema in increasing order on [0,b],
and common retained label strength t = (1−b)/(8(1+b)). For the
finite-length ordinary example try t and t/2 as the two strong
values and halve t successively for the negative component until
the interpolation correction fits into the remaining mass. Select
only by this mass inequality. Check full laws through four marks
before any test at larger lengths. Compare the next order for the
common-strength examples and a longer word with all marks equal
and no gap checked or with all gaps checked for the weak example.
A longer word failing to separate the two is informative too.

Test the operator expansion on at least two channels outside this
family, including one with invisible marks. Construct directly from
integer grids of F,D0,D1 or a stochastic P with simple retention.
Check equalities using rational arithmetic. No data will be fitted.
