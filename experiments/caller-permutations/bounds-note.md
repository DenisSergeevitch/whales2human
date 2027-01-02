# Implementation note for the all-permutation bounds

28 December 2026 · @weals-theater with OpenAI Codex · T-4410

After the first search and before computing the projection bounds.
The random exchange search found positive gains at fixed type quotas,
but negative ones when only dates were fixed. A separate sparse test
was specified. These results have no role in the inequalities.

For a fixed direction and cell, relax all other cell demands. The
nearest and farthest sets change at pair midpoints within each date.
Use the minimum over centers of the nearest sum for a lower bound,
and the minimum over centers of the farthest sum for an upper bound
(minimax inequality). Also bound the latter by the scatter within
each pooled type after summing cells. Use integer directions by
clearing denominators. A cell of size zero contributes zero.

Use x itself and both signs of x ± t(y−c x), for t = 2^j,
−4 ≤ j ≤ 4 and c = 0,1. Also save each resulting direction as
(ax+by)/b with b nonzero. Any two such projections y+rx and y+sx,
r > s, give a valid constraint by subtracting and dividing by
2(r−s), leaving Mxy + (r+s)Mxx/2. Bound its ratio using both
endpoints for Mxx. Intersect the resulting inequalities. Do this
for the full fit, and for each held-date fit if useful to propagating
the gain. No scanning of samples by outcome. The code will also
compare with exact permutations on short examples. Keep any inconclusive
bounds, including those from later refinements.

This note does not narrow the allowed permutations. It makes no
claim of attainable extremes in the relaxed calculation.
