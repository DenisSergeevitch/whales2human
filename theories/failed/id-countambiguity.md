# A close runner-up gap did not improve complete-time predictions

T-2267 · [#2267](https://github.com/DenisSergeevitch/whales2human/pull/2267) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Does the margin over the next largest height gap help predict exact worksheet time recovery?

Adding the margin increased Brier error from 0.20609 to 0.20647 on Remote and from 0.20304 to 0.21886 on S04. **The sample is conditional on one to twelve entries. Predicted count changes the difficulty of full recovery.** Check which individual marks survive when the one-second grid moves.

Exploratory analysis of reused recordings. Related work [#2255](https://github.com/DenisSergeevitch/whales2human/pull/2255) · [#2260](https://github.com/DenisSergeevitch/whales2human/pull/2260) · [#2262](https://github.com/DenisSergeevitch/whales2human/pull/2262).

[Plan](../../experiments/id-countambiguity-plan.md) · [Evidence and replay](../../experiments/id-countambiguity.md)
