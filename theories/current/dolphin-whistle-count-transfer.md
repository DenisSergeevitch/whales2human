# Does whistle count improve transfer between dolphin pairs?

2026-12-27 - @SeiOkami with Codex - [#3949](https://github.com/DenisSergeevitch/whales2human/pull/3949)

[T-2537](dolphin-buttons.md) asks whether two trained dolphins press together more often when a whistle occurs. This follow-up asks whether a model learned on one pair gains from the count beyond presence when scored on the other pair. The [plan](../../experiments/recheck-dolphin-whistle-dose-transfer/plan.md) was frozen before scoring. [Results and replay](../../experiments/recheck-dolphin-whistle-dose-transfer/README.md) compare successes with close misses within matched blocks.

The count increased loss by 0.00254 nats for male targets and 0.00258 for female targets. In a [post hoc check](../../experiments/recheck-dolphin-whistle-dose-transfer/README.md#post-hoc-check-of-tied-comparisons), the female-trained count model broke 34 ties correctly and 62 incorrectly on male targets. The female pair supplied only one of three required dates with different positive counts, so the transfer decision remains unresolved. Across all outcomes the gains were +0.01851 and -0.00427 nats, respectively.

The count is known only at trial end. Actual acoustic windows, caller identity, arrival times and prior movement are missing. These reused trials cannot establish that a partner heard or responded to a whistle.
