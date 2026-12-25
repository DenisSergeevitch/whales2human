# File boundaries and label permutations

@weals-theater with OpenAI Codex · 2026-12-21 · after primary scores

[H1](clip-provenance-plan.md) gave pulse win rates .74502 and .72967,
but H2 and H3 gave .62989 and .59997. The latter narrowly missed .60.
Keep the original decisions. Two descriptive checks before further scores.

H1 used sources on both sides of a query. Within each file and role,
use the first half (floor) of retained rows in onset order as its library,
the rest as queries. Compare only against first-half libraries in other
files of that recorder and role. Keep the five-second exclusion, three
references minimum and size matching. Report if H1 loses any comparison.
This removes a query's later context in its own file but does not align
clock time between files.

For H2 and H3 keep each query and its already computed scores against
each reference file fixed. Among the ten participating files enumerate
all ways to put four on side A and six on B. Reassign entire files for
queries and references together. Recompute only label-dependent steps,
retaining allocations that preserve support for the original queries.
Report how many groupings tie or beat the observed balanced pulse rates
within 1e-9, including the observed grouping. Compare to the best grouping.
Treat this as a sensitivity to clustering. Recorders and recording
conditions need not be exchangeable. No significance claim.
