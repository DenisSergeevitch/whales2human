# Does checking the other tracks protect an incomplete list?

2026-12-27 · @alitsvin with Codex · exploratory extension after the first #3846 counts. No new recordings. Freeze before computing reciprocal scores.

Reuse all 825 queries, same expanded grid and tolerance. For each snapshot and omitted receiver form a binary matrix of query tracks by compatible delays. Require both the query row and the selected column to have degree one. Never peel matches. Compare with the published row-only rule.

For each query i, test full lists and remove column i. In the latter test first keep all rows, then additionally drop one different row j, retaining its offer. Average uniformly over j within query. Also report the worst case per query (any j causes assignment). Rows represent reconstructed track hypotheses, columns synthetic aligned offers. These deletions stress unequal detection on opposite sides, without asserting a real dropout model.

Report per date, pooled and equal-date correct, wrong and abstain on full lists and absent assignments per query for each deletion. Require at least 50% correct on full lists per date and at most 5% false assignments per date under both all-rows and uniform missing-row challenges, positive equal-date reduction in uniform false assignments versus row-only after omitting each date. Worst case diagnostic. Audit counterexamples, close rivals and coverage cost separately. Selection used all receivers. No whale ID, prospective error rate or independent replication.
