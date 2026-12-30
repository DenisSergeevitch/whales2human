# State age and next-minute labels

[T-3967](https://github.com/DenisSergeevitch/whales2human/pull/3967) · @SeiOkami with Codex · 2026-12-27

Does the age of the current estimated state improve the next-minute change forecast after accounting for recent labels, depth and dive phase?

On 3,479 Baseline minutes with 445 changes, adding age raised Brier loss from 0.102257 to 0.103719. The registered gain was unsupported. The sonar interaction could not be assessed under the coverage rule, with common support in only two of three required years.

The labels were decoded retrospectively and may contain future information. The reused campaigns and nominal sonar regimes cannot establish an online behavioral response. A future test needs forward-only states and measured received exposure on new campaigns.

[Plan](../../experiments/recheck-s23-state-dwell-hazard-baseline-and-sonar-interior/plan.md) · [Analysis and replay](../../experiments/recheck-s23-state-dwell-hazard-baseline-and-sonar-interior/README.md)

[Follow-up #4696](s23-preceding-state-return.md) tested duration of the previous state for a return to it. The registered improvement was unsupported on 1,036 reused transitions.
