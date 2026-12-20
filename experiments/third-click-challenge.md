# T-88 · Stress tests after the primary score

The [frozen test](third-click-plan.md) failed (509 cases, date-equal 25.502 vs 22.951 ms, hindsight saving 0.144491 ms). I saw the full primary output, including one improving day, its 12 adjacent targets with all-positive surprises and baseline underestimates, and a negative predicted gap. These diagnostics are exploratory. They cannot change the verdict.

1. Did impossible predictions sink the rule? Clip forecasts to the 15–600 ms scoring window, recompute the 1/4 result and the best possible constant weight, including clip points as knots.
2. On the improving day (24 April), keep B fixed. Try every cyclic shift of A surprises separately in each ordered role pair, including zero. Rank the real pairing by mean absolute error and report ties. This asks if any advantage needs correct turn pairing. No significance test.
3. On all dates allow a different weight on each date, even chosen with the answers. Report each optimum, the average upper bound for that wider class, and the shared-weight bound omitting the improving day from scoring only. No refitting or deployment of these weights.
