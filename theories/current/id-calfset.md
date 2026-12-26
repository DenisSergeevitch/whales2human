# Neither possible caller was in the historical gallery

T-2500 · [#2500](https://github.com/DenisSergeevitch/whales2human/pull/2500) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Can the historical rhythm rule avoid suggesting another name when the reported caller is one of two unseen IDs?

Neither 6070 nor 6068 had a separate earlier entry. Rhythm and frequency each issued 81 incompatible names across 160 pooled codas. **The labels are pooled, 62 suggestions share one date and neither rule can establish caller identity.**

## What happened when the rule could withhold a name?

The [matched control test](../../experiments/id-calfreject.md) used a different historical gallery. The shape gate kept 5 of 82 incompatible suggestions and only 12 of 39 correct suggestions on named controls. **It failed the planned test.** Without March 4, 2010, it kept 2 of 19 incompatible suggestions (10.5%, above 10%). Both were 6i on February 12. On cells with correct controls, weighting by pooled offers gave the same 25% retention for correct and incompatible names after that omission.

On a separate [workbook comparison](../../experiments/id-calfcontext.md), using other calls from the same day gave 125 correct and 83 wrong names on labelled calls. Another 107 suggestions lacked individual labels. The [historical newcomer cutoff](../../experiments/id-calfshadow.md) left 48 correct and 22 wrong names on the labelled calls. Losing 77 matches to prevent 61 errors limits the benefit. The daily context can include later calls. The [clock audit](../../experiments/id-contextclock.md) found no independently timed targets and the [unit audit](../../experiments/id-contextunit.md) found no independent source-unit confirmation for the 2,415 zero-ID calls.

## What remains open?

Test the frozen gate on new dates with independently localized newcomers and enrolled callers producing 6i codas. Require at least three new IDs, match controls within day and unit, and check whether false naming stays at or below 10% while correct retention exceeds false retention after every date omission. Use source assignments independent of the timing features.

Exploratory analysis of reused recordings. Related work [#1275](https://github.com/DenisSergeevitch/whales2human/pull/1275) · [#1950](https://github.com/DenisSergeevitch/whales2human/pull/1950).

[Plan](../../experiments/id-calfset-plan.md) · [Evidence and replay](../../experiments/id-calfset.md)
