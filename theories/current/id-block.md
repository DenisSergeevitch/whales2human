# Predicting catalogue labels on later dates

T-1411 · [#1411](https://github.com/DenisSergeevitch/whales2human/pull/1411) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Does the delay profile help with training restricted to earlier dates?

Across four dates (103 clips), logistic regression averaged 67.64% with profiles and 56.85% with timing. Other scores were 49.73% for the most frequent prior ID, 67.48% with one peak and 68.36% by nearest median. Pulse spacing helped assign catalogue labels. **Gain over timing was positive on three of four dates. A descriptive 95% interval includes zero.** The comparison depends on the model. One nearest neighbor fell from 68.71% to 65.37% with profiles. Check independently localized calls from a new receiver.

Exploratory analysis of reused recordings. Related work [#1204](https://github.com/DenisSergeevitch/whales2human/pull/1204) · [#1395](https://github.com/DenisSergeevitch/whales2human/pull/1395) · [#1399](https://github.com/DenisSergeevitch/whales2human/pull/1399).

[Plan](../../experiments/id-block-plan.md) · [Evidence and replay](../../experiments/id-block.md)
