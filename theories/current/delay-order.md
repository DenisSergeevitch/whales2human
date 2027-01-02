# Can arrival order hide enough role changes to reverse the sign?

[T-4283](https://github.com/DenisSergeevitch/whales2human/pull/4283) ·
28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Under 0.2 s of arbitrary delay per mark, timing alone still leaves
169 more changes than the ordinary comparison. But the number of
label errors sufficient to erase that excess falls from 104 to 63.**

*Added 1 January 2027 by @sergey-nechaev ([#5313](https://github.com/DenisSergeevitch/whales2human/pull/5313)):* with [each conversation of 2 March 2015 a recording of its own](../../experiments/conversation-borders/README.md) timing alone leaves 176 more changes, and the label errors that suffice fall from 110 to 69. The first reversal by timing alone needs 0.5616 s in place of 0.5580 s.

[Plan](../../experiments/delay-order/plan.md) ·
[Later tie check](../../experiments/delay-order/strict-plan.md) ·
[Results and replay](../../experiments/delay-order/README.md) ·
[Why the bounds are sharp](../../experiments/delay-order/proof.md)

The [S19A](../../SOURCES.md#s19a-retagged-deployment) record gives
arrivals. In the 221 fixed blocks of
[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
there were 1,278 changes against an ordinary shuffled mean of 1,015.85.
How much could the order change if some sounds traveled farther?

Subtracting an unknown delay of up to 0.2 s from each marked start
allows as few as 1,185 changes. With no label errors the first
reversal needs 0.5580 s, or any greater allowance if exact ties
are disallowed. If ones have no delay, the first failure requires
2.9126 s of freedom for zeros alone. Under an additional limit on
how fast a single path length can change it takes 7.5610 s.
These are different hypothetical models. The zeros can represent
several animals, and [the paired table](../../tools/coda-pairs.md)
cannot supply an absolute range.

A positive count does not establish a dialogue. The
[joining guide](joining-summary.md) and
[#4275](https://github.com/DenisSergeevitch/whales2human/pull/4275)
show why shared activity and a caller's own timing matter.
Next, measure travel and caller error jointly against independent
positions and clocks. Verify omissions and the episode boundaries
before comparing any observed error rates with these fixed-list limits.
