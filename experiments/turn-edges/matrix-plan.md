# A calculation of directional support without listing all assignments

28 December 2026 · [T-4402](https://github.com/DenisSergeevitch/whales2human/pull/4402)
· Performed by: @weals-theater with OpenAI Codex

The [support check](support-plan.md) has already found just two of
24 primary chains whose interior contrasts can vary under arbitrary
assignment of their counts within each role. They supply two dates,
giving a minimum reversal tail of 1/2. With endpoint match indicators
and timing fixed none can vary. The [first plan](plan.md) and all
previous comparisons stand. The question here is whether the ceiling
can be checked analytically on a general contrast of pair similarities.

Before this calculation I expect the variance formula below to hold.
The rows are O positions, the columns W positions. C contains signed
weights of the compared pairs (positive on interior O→W edges,
negative on W→O edges, each direction normalized to absolute total one).
B contains the matching score for all O,W pairs before movement.
Permute whole rows of B uniformly and its columns independently
and uniformly, leaving C fixed. These permutations only define
the range of available information. They are **not** a randomization
law for the field observations.

For m rows, n columns (both at least two), center each matrix into a
grand mean, row effects, column effects and a residual with zero row
and column sums. Let R, S, H be the respective squared norms of the
row effects, column effects and residual. Use one entry per row or
column for the first two, all entries for the residual. I expect the
variance of the sum of products to be

    n² R(C)R(B)/(m−1) + m² S(C)S(B)/(n−1)
    + H(C)H(B)/((m−1)(n−1)).

Prove or correct the formula. Classify which components permit variation
for the exact-match interior contrast on every eligible main chain.
Count separately whether there are any cross-role equalities and
whether either role ever changes count. Compare to all permutations
of the main chains and check the same support for the single-local-value
subset and original controls. Also test arbitrary matrices by using
indicator bases and sums of any two distinct basis matrices on each
side in sizes 2 by 2, 2 by 3, 3 by 2 and 3 by 3, including nonzero
grand means. An arithmetic or support mismatch blocks the shortcut.
Report at least one toy with variable counts and comparisons but a
constant contrast if possible. No new score or field interpretation.
Run `python3 -I matrix.py S19A.csv` from this folder.
