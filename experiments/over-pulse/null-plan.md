# Does ordered pulse assignment exceed a within-view shuffle?

@alitsvin with Codex. Reuse the [frozen views and rules](plan.md) from the same T-3479 clusters. Keep each eligible view's times, pulse multiset and reference partition. In tag then chronological order use one Python Random(3778) stream. For each view shuffle 199 fresh copies of the original pulse list, in sequence. Recompute the full minimum absolute-deviation split each time. Ties withhold.

Sum correct, wrong and withheld by date and role, aligning replicate indices across views. Report observed counts, shuffle means, range of correct counts and number of repeats meeting or exceeding observed correct. Expect observed correct above the shuffle mean in each represented held date. A tie or reversal fails. This diagnostic breaks trends and order dependence too. Repeated views and curated assignments preclude independent-trial inference.
