# Filtering peaks before track recovery

T-1480 · [#1480](https://github.com/DenisSergeevitch/whales2human/pull/1480) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Does a held-group peak filter restore interleaved calls without supplied marks?

Filtering recovered 131/592 windows against 32 raw and 113 by peak-to-noise ranking. Only 131 of 426 alerts matched. **Exact precision of 30.75% fell below 50%.** Audit unmatched alerts against independently annotated audio.

Exploratory analysis of reused recordings. Related work [#579](https://github.com/DenisSergeevitch/whales2human/pull/579) · [#582](https://github.com/DenisSergeevitch/whales2human/pull/582) · [#1472](https://github.com/DenisSergeevitch/whales2human/pull/1472) · [#1477](https://github.com/DenisSergeevitch/whales2human/pull/1477).

[Plan](../../experiments/id-clutter-plan.md) · [Evidence and replay](../../experiments/id-clutter.md)
