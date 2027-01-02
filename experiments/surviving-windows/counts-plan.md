# Exploratory finite-table note

T-4405 · 28 December 2026 · @weals-theater with OpenAI Codex

The [initial plan](plan.md) suggested a sign check on counts.
This note first appeared publicly with the results, so the order
of derivation and checks is not independently verifiable. Treat the
count calculation as an exploratory extension.
Write D = det H, A = tr(G adj H), B = tr(T adj H) and
C = tr(G adj T). Try

    D² det K = D²−AD+AB−CD+det G det(H−T).

On n independent qualifying runs use the 12 counts described in
the plan. For each allow a radius ceil(sqrt(25 n/8)) in count units
around the count, clipped to [0,n]. Use interval arithmetic in the
displayed formula and in D. Require the rank check and strict sign
to hold over the whole rectangle before reporting a direction.
Prove a wrong direction has probability below 5% under separable
survival. Missing audits or dependent runs fail this guarantee.

Use exact integer panels multiplying the two expected tables in
the missing-denominator example by 10^j times their least common
denominator, j from 0 to 10. Report the first tested scale giving
a direction, or none. These idealized panels do not give statistical
power. Check that the neutral and singular examples never produce a
direction on the same grid. Separately compare the determinant to
direct physical coordinates for a nonsymmetric example under row
and column survival. The repeated scales are diagnostics, never a
sequential rule for looking until a test passes.

For the length-only counterexample keep survival constant and
retained eigenvalue −1/2 with truthful destination labels. Use
an initially uniform state. For linked versus pooled answers try
Q equal to 1/2 times a symmetric kernel of second eigenvalue −1/4,
F with row sum 1/4 and eigenvalue 0 or 1/4. Use mark-one operator
in the common eigenbasis with first entry 1/4, two off-diagonals
1/32 and final entry zero. For the no-third-mark counterexample
try no misses, constant 3/4 survival and true eigenvalues ±1/4
with off-diagonal entries 1/16 in the mark operator before scaling.
These are constructed tests, not fitted detection rates.
