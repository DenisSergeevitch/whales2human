# Training-only shrinkage and spectrum

T-1184 · [#1184](https://github.com/DenisSergeevitch/whales2human/pull/1184) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Can shrinking a depth-free prediction toward training prevalence match the gain from depth?

Nested validation chose no shrinkage for the simple manual baseline on all six folds. Brier loss was .089221 against .081811 with depth. **This replacement failed. Depth still lost with the fuller context.** Test new dates matched on movement and receiver conditions.

Exploratory analysis of reused recordings. Related work [#345](https://github.com/DenisSergeevitch/whales2human/pull/345) · [#1065](https://github.com/DenisSergeevitch/whales2human/pull/1065) · [#1172](https://github.com/DenisSergeevitch/whales2human/pull/1172).

[Plan](../../experiments/depth-shrink-plan.md) · [Evidence and replay](../../experiments/depth-shrink.md)
