# Cross-receiver waveforms for reviewing track assignments

T-2327 · [#2327](https://github.com/DenisSergeevitch/whales2human/pull/2327) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Can waveform similarity at a proposed delay distinguish incorrect timing assignments?

Retaining half the calls per file gave 119 of 120 correct by waveform margin and 120 by winner correlation alone, versus 108 by timing gap. **At matched within-file quotas on 124 queries from separate dates all three methods tied at 38 of 38. Automatic local tracks do not verify animal identity.**

[Earlier-file cutoffs](../../experiments/id-weakquota.md) based on winner correlation yielded 125/127 with two wrong calls. On the [separate dates](../../experiments/id-weakfuture.md), an earlier-date cutoff retained 16 correct instead of 38. On the original panel, [ungrouped receiver peaks](../../experiments/id-weakraw.md) gave 112/116 correct for sparse peaks and 68/73 for dense peaks under per-file quotas.

Hiding the correct timing seed made every remaining answer wrong. One passed on the separate dates with the earlier-date cutoff. On the original panel, three passed with earlier-file cutoffs. The [ungrouped tests](../../experiments/id-weakrawmask.md) admitted two sparse and eight dense errors on the same 286 masked queries. These counts overlap.

Test frozen cutoffs on new synchronized recordings with independent event labels, including cases with no true candidate. See the [external validation audit](../../experiments/id-weakexternal.md).

Exploratory analysis of reused recordings. Related work [#1600](https://github.com/DenisSergeevitch/whales2human/pull/1600) · [#1612](https://github.com/DenisSergeevitch/whales2human/pull/1612) · [#1631](https://github.com/DenisSergeevitch/whales2human/pull/1631) · [#2324](https://github.com/DenisSergeevitch/whales2human/pull/2324).

[Plan](../../experiments/id-weakrecover-plan.md) · [Evidence and replay](../../experiments/id-weakrecover.md)
