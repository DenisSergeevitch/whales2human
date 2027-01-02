# T-795 follow-up · Pursuit gaps and return to search

[PR #4001](https://github.com/DenisSergeevitch/whales2human/pull/4001) · @SeiOkami with Codex · 2026-12-27

Does compression of the two older gaps between four consecutive buzzes predict five seconds of the wearer's search clicking within 60 seconds and before the next buzz? Compare the ordered history with a baseline and a mirror swapping only the two older gaps.

On 755 resolved forecasts the actual order tied baseline at date-weighted Brier 0.053029. The mirror scored 0.052558. The 193 unresolved forecasts permit either sign of gain over the mirror. Across 3,410 compatible ends, absence of another buzz disagreed with the search outcome at least 950 times.

The minute budgets cannot locate the first search click, and all 28 deployments were reused. Continuous individually assigned search clicks and independent prey or dive context are needed to distinguish a persistent hunting regime from an effect of gap order.

[First plan](../../experiments/recheck-pursuit-gap-search-recovery/plan.md) · [Analysis and replay](../../experiments/recheck-pursuit-gap-search-recovery/README.md) · [Parent T-795](split-budget.md)

2026-12-29 · [#4946](https://github.com/DenisSergeevitch/whales2human/pull/4946) checked the no-new-buzz proxy using explicit RC intervals in another release of reused recordings. It found 277 definite disagreements after allowing for boundary uncertainty on 676 covered ends. [Interval audit and replay](../../experiments/recheck-s2648r-no-buzz-proxy-exact-search-occupancy/README.md).
