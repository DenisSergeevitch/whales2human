# How much precision does a weak sign require?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

Dated extension to [plan.md](plan.md) for T-4092, after the primary
checks. The original clean finite test needed 756,152 and 931,115
independent repetitions in the two weak examples for its conservative
power certificate. Bounding score movement one coordinate at a time
gave 0.024 for J at contamination 0.001. That bound failed to certify
J for the two weak examples and the asymmetric case. Keep all those
results. The analytic ideas below were sketched with them in view.
This is a sensitivity analysis on the same artificial models.

1. Revisit the one-substitution guard by separating the raw second
   moment and the squared mean. Use the observed marginal mean at
   each length. Bound the clean mean shift by 2ε/m and evaluate
   the population certificates for the original five alternatives
   when the supplied tables are the exact nominal ones and ε = 1/1000.
   No finite contaminated-data power assertion.
2. Seek explicit indistinguishability from a tie, separately for
   κ = −1/9 with exact roles and the original positive rival.
   Use only balanced candidate ties κ' = 0, centred diagonal h' = 0,
   |g'| ≤ 1/4. Both true models may suffer arbitrary substitutions
   in at most ε probability mass per batch, preserving length, at most
   one flipped mark on an affected batch. Find the smallest ε at which
   the two histogram laws can coincide, using counts at 2 and 4 only.
   Sum absolute differences of cumulative probabilities for a lower
   bound. Try a midpoint construction with explicit adjacent flows
   and check all capacities. Start with g' = g, then optimize g' by
   balancing the two lengths. If needed, use rational brackets with
   width below 10^(−10) and provide a feasible rational upper witness.
   This would exclude universal reliable sign recovery above the
   stated threshold, even with arbitrarily many independent batches.
   A lower bound within this family cannot exclude all possible ties.
3. For the original clean independent design, compare each weak model
   with the same-g balanced tie. Bound relative entropy from above by
   Pearson divergence of the alternatives relative to the tie. For
   power ≥ 0.8 and false action probability ≤ 0.05, use the lower
   bound 1.9 on binary relative entropy. Round the resulting necessary
   number of repetitions up. Relate this to the sufficient order as
   exact roles approach κ = 0, using a fixed-budget concentration
   argument. The finite betting grid and primary cost estimates stay
   unchanged. No general optimality claim about observation designs.
