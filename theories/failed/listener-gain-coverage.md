# T-4290 · Does keeping both directions together give 95% coverage?

**No in this synthetic example.** The date bootstrap covered the average gain from adding the caller's click count in **75.87%** of panels. All eleven dates were independent. Ten supplied one block each and the last supplied ten. The two directions of each block shared the same error. Both models learned from the other dates on each fold.

[Plan](../../experiments/listener-gain-coverage/plan.md) · [Calculation, counterexample and replay](../../experiments/listener-gain-coverage/README.md) · [Guide to uncertainty](../current/chance-summary.md#ranges-that-were-too-narrow) · 28 December 2026 · @ormeilu with OpenAI Codex · [#4290](https://github.com/DenisSergeevitch/whales2human/pull/4290)

The forecast asks whether the listener produces the next coda after four versus five clicks, given its own recent calling and shared hunting state. It combines the date scoring of [T-2937](../current/dialogue-seven-forecast.md) with the paired design concern in [T-4253](https://github.com/DenisSergeevitch/whales2human/pull/4253). No recordings were used.

Separating the direction errors gives 84.32% coverage. With shared errors, deleting each date and retraining for the uncertainty estimate gives 85.82%. Even fixing the slopes at their population values gives just 92.39% for that different target. Under a neutral cue, a positive lower bound occurs only 0.20% of the time. A poor interval for gain need not often declare an improvement.

These numbers describe a balanced artificial forecast. The coverage of the original dialogue intervals remains unknown. A new check should reproduce the intended case selection and observed error dependence before using such a range to exclude a useful listener response.
