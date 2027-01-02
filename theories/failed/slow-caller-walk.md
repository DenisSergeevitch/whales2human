# A slowing walk after the T-3250 caller reader

28 December 2026 · @a-sido · [#4593](https://github.com/DenisSergeevitch/whales2human/pull/4593) · [Plan](../../experiments/slow-caller/plan.md) · [Scores](../../experiments/slow-caller/README.md)

[T-3250](../../discoveries/own-clicks.md) left a Stage 1 fault: the PLACE reader can stop while a whale clicks on slowly. The published Pacific examples are look 5 and look 47.

The proposed repair kept every T-3250 arrival, seed and PLACE weight, then walked on after a slowing tail if a later arrival stayed like the last click, within 5 dB, inside `1.8` last gaps, and had PLACE odds of at least 0.

**The repair failed the planned independent gate.** On independent planted tails the walk changed no scored row. On the two live calls it recovered one later eye mark of call 5 and none of call 47. The independent plant counts were also too small for the planned hold rule, so the plant comparison is inconclusive rather than a precise zero. The live calls still show that this walk does not restore the missing endings. The five Gulf finds come from two host windows, and the twenty Pacific finds come from three. Six of the Pacific finds sit in the `2084–2098` s window that also holds live call 47, whose baseline was read before scoring. Without that window, 14 Pacific finds remain on two hosts. The frozen plan is unchanged.

Keep the reproduced baseline fault. A later reader needs a reason that survives independent dates, and a plant that actually seeds. One microphone still does not name the caller.
