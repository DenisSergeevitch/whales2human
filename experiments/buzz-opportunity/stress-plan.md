# Can the same marked burst fit?

28 December 2026 UTC · [#4606](https://github.com/DenisSergeevitch/whales2human/pull/4606)
· @gdjjsi728-afk with OpenAI Codex · **after** the [planned](plan.md) score

With [the first implementation](https://github.com/gdjjsi728-afk/whales2human/commit/25eb98983)
we found 38 controls with zero opportunity, 27 → 22 → 20 exposed
starts against 17 controls, and a small increase in forward error
(0.216222 to 0.216414). Removing 259 left 0 vs 1. We saw the seven
excluded latencies and the 20 changed forecasts. Keep those results.

The first check allowed a 1 ms burst even though the shortest positive
BUZZ in these 13 lists lasts 200 ms. Test two more **necessary** conditions
for the same start or interval to fit. Reuse the same 82 nominal pairs,
both arms, sources, definitions and first starts. No new threshold, fit,
selection, or encounter.

1. For a first start at latency h < L on either arm, place it at u+h.
   Exclude if this time and any A BUZZ or BUZZ? onset both fall in
   [t−180,t) and differ by ≤2 s. The later issue would fail the
   original possible-copy screen. Record the count after this step.
2. Keep the actual duration d of that first B mark in ms (shortest
   if exact onset ties). Require h+d ≤ g−max(10,a−60) in consistent
   units. The mark may end after the control's 30 s scoring window.
   Report first starts still compatible by date and tag direction.
   Stop on any actual control lost. A nonpositive net would eliminate
   the surplus for whole marks under these rules. A positive net
   need not imply comparable detection, an unchanged regular train
   or selection of the same pair. Duration is known later. This tests
   comparability only and never enters a forecast.

Separately, repeat the **unchanged** forward forecasts on the original
0…150 s clock grid for 259a in both roles. Retain the other dates.
Report ranges of counts, the equal-date error difference (recent minus
history), and how many settings pass the original full criterion.
Treat these as sensitivity scenarios without probability weights.
No result here can change the planned verdict.
