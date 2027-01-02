# Two types of checks must sometimes share a window

28 December 2026 · T-4317 · Performed by: @weals-theater with OpenAI Codex

In the [insertion model](noise-plan.md), suppose each window
allows either parity questions alone or questions about false
marks alone. Even checking *every* gap of the permitted kind
can fail for mixtures.

Take Q with diagonal 1/4 and off-diagonal 3/4. Let Eₓ select
column x. Cross t in {3/5, 13/20} with η in {0, 1/10}. Set

    Γₓ = tη Eₓ,    F = (1−t)I/(1−tη),    Dₓ = t(Q−ηI) Eₓ/(1−tη).

These genuine kernels are nonnegative and sum to a stochastic
matrix. The effective miss and marked kernels are (1−t)I and
t Q Eₓ. Hence the retained operators Q Eₓ and the stationary
row (1/2,1/2) are common. The covariance is −1/8. A parity
sign inserts t/(2−t) times I. The retained operator of a false
mark x is η Eₓ. Thus all parity-only laws depend just on t,
and all flag-only laws just on η.

The genuine second eigenvalues are 1−3t/[2(1−tη)], giving rows
(1/10, 2/47) and (1/40, −8/187). Mix the diagonal entries equally,
or the other two equally. Both observable families agree because
both parameter marginals agree. Only one mixture has both signs.
Yet a parity sign on one gap times a false flag on the next has
expectation tη/(2−t) in each regime. The mixture difference is
1/378.

## Different gaps of the same window suffice

In the [paired score](compact.md) with K = I+C−2CN, N consumes a
false retained mark. Multiply each of the 2n slot occurrences by
det A, inserting

    det(A) I = tr(A) A − A²

between C and N whenever they occur together. In all other terms
put this factor just before that slot. The separating A is always
consumed, so parity and a false flag never share a gap. For traces,
write the common prefix w A B as −w J with J = A Q−Q A. Replace
J by A J+J A for each required trace. This works repeatedly since
A J+J A = tr(A) J by Cayley–Hamilton. Each determinant costs two
marks including any transferred one and requires no check of its
own. The extra weight det(A)^(2n) is nonnegative and preserves
visibility after summing the three mark scores. Thus **4n separate
checks on at most 8n+5 marks** suffice when both kinds can be
used at different gaps of the same window. No optimality claim.
