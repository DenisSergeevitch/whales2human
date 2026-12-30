# Can the repaired counts coexist when only raw delay distributions are fixed?

Performed by: @weals-theater (with OpenAI Codex)

Follow-up to the [fitted-family check](https://github.com/weals-theater/whales2human/blob/f641be1ac271bb2db383336ad6c8ed3f734fdace/experiments/early-race/plan.md). Before trying these maps we know the original and repaired counts, the older marginal lower bound and the result of the narrower check. This is an existence argument on the same fitted rates and selected observations, with no new sample.

**Question.** Allow a different coupling of the raw clocks in every window. Are both observed C counts and the early joined C count simultaneously attainable in expectation? Test the two repairs together and the same repairs with S01 onsets. On each, require strict inequalities enclosing 41 early and 100 total joined C wins, plus 326 plain C wins, after conditioning on at least one return in each resolved window. Repeat both readers. Stop short of an existence claim for any version missing a strict side. No claim of sharp endpoint bounds or of one common rule.

Use full ranks V (C) and U (W), uniform on [0,1]. Ranks above c=G(15) or w=F(15) denote no mark by the horizon. For joined windows let g=G(3). Use a strict upper bound B on G−F through three seconds. Take q=min(g,B) or min(g,B+0.05). Map V in [0,q) to the top q W ranks, and [q,g) to the bottom g−q. Thus at most q can win early. At least min(q,1−F(3)) win early. In each case the remaining V ranks [g,1] go to [g−q,1−q] by either of two translations with wrap.

* Low total. Choose p=min(c−g,max(0,D−q)) with D strictly above G−F on [3,15]. Send the first p of [g,1] to the top p of the remaining W interval. The other ranks take U=V−q−p. At most q+p can win overall.
* High total. Choose k=max(0,min(c−g,1−q−g−A)) with A strictly above F−G on [3,15]. Send the first k to the top k of the remaining interval. These k win in addition to all early wins.

For plain windows use g=q=0 and the whole horizon for D and A. For either map ranks V>c take U≤V−q. Thus the probability d of at least one return is at least max(c,min(1,w+q)) and at most one. Use outward rounding. Bound CDF differences from rate endpoints and subdivisions with hazard increments at most 1/32 using the linear interpolation remainder for each exponential CDF. Increase strict upper bounds by an extra grid unit.

If all four joined corners have the stated signs relative to the target, the target lies inside their convex hull. Plain totals need only bracket the target separately. Conditional mixtures are allowed because any desired post-selection weights λ can be obtained before conditioning by weighting the maps proportionally to λ/d in each window. This construction permits both the identity of starters and their conditional delay laws to change with dependence. It cannot serve as a witness for the fitted T-3462 rank model.
