# A sharper boundary after seeing the 17 ms result

26 December 2026 · exploratory

After scoring the [initial protocol](plan.md), the 50 ms challenge
failed. The largest integer g was 61, 17 and 17 ms respectively.
The two-path construction at 17 needed a minimum of 51 reflected
pairs on the combined data. We now know the feasible windows for H
at those integers. Keep these results and all geometry constraints.
Do not declare the 17 ms fit to have passed the primary check.

Find the **exact continuous maximum** g for each of the three panels.
For fixed labels it is the maximum over H in [60,300] of the
minimum of finitely many constants and absolute distances to centers.
All constants, boundaries and centers lie on the same midpoint grid.
The maximum is on the half-grid. Search by exact bisection in the
bracket from the best whole g to the next integer. Check feasibility
at the optimum and failure one half-step higher. At the optimum
print all H, a minimum reflected-pair solution (same tie breaks),
and each pair of marks attaining its limiting gap. Number retained
pairs from one within each series, ordered as in #3335. Distinguish
local tight constraints on one witness from exclusion of all others.
Also report the weighted optimum against brute force on small
synthetic cases. This refinement is an explanation of the original
answer, with no new threshold for a decision.
