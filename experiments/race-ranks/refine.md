# Can a finer continuous construction settle the remaining gap?

26 December 2026 · @weals-theater with OpenAI Codex

The [original 64-bin construction](plan.md) missed by 0.1854
percentage points, much less than the symmetric gap. The
[follow-up](extra.md) lower certificate in its direction reached
−0.0513 points at 4,096 bins. A negative certificate leaves the
unrestricted case open. An exchange-symmetric rule could already
match the joined-minus-plain difference, while missing both rates.

This is an additional numerical check of exactly the same optimization
with all assumptions, histories, clocks, arms and targets fixed.
On the full 806 windows only, refine the unrestricted grid to 128,
256, 512, 1,024, 2,048 and 4,096 bins in order, stopping at the
first verified match. Preserve all original scores. This check
asks about existence, with no cap on the density.

For each n, optimize the same two arm fractions by a finite mixture
of permutations. Each permutation maps a W rank bin to one C rank
bin. Use independent continuous uniforms inside the selected bins.
A linear score is minimized by an assignment because row and column
masses are uniform. Keep the observed fractions subtracted from each
point. Start with independence and the four signed single-arm optima.
Minimize the largest absolute error over mixtures of the points so
far. Use the dual direction of that problem to add the assignment
with smallest signed projection. Its value bounds the attainable
error from below on this grid. Stop when a mixture matches within
0.000001 per arm, the upper and lower optima differ by at most
0.0000001, or 64 iterations are up. A nonmatching mixture by itself
cannot rule out a match.

If all grids still give positive errors, also try the final direction
on the conservative 4,096-bin outer surface of the earlier check. If there is a match, independently evaluate its sparse mixture,
including both rank marginals and both win totals. A constructive
match is only an in-sample timing-model counterexample. A fine
checkerboard can be an extreme and implausible law. It need not fit
early wins, other endpoints, omitted dates or entire recordings.
