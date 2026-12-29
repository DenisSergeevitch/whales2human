# Which missing calls could erase excess changes of role?

[T-4286](https://github.com/DenisSergeevitch/whales2human/pull/4286) ·
28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**At the first possible erasure in [#4238](https://github.com/DenisSergeevitch/whales2human/pull/4238),
every correction needs a run of at least 14 consecutive missing
starts of the opposite role at one outer edge.** Without the largest
date, the first erasure needs at least 20 together. These are
requirements of an omission-only model. We have no direct evidence
of such a missing run.

[Initial plan](../../experiments/hidden-intervals/plan.md) ·
[Later edge test](../../experiments/hidden-intervals/edges-plan.md) ·
[Later concentration test](../../experiments/hidden-intervals/concentration-plan.md)
· [Methods and results](../../experiments/hidden-intervals/README.md)
· [Two proofs by lower bounds](../../experiments/hidden-intervals/proof.md)

The [S19A](../../SOURCES.md#s19a-retagged-deployment) marks form
150 uninterrupted lists after breaking at file or date changes
and removed rows. Within each list a gap over ten seconds makes
a block boundary which adding missing starts can remove. We count
changes between two labels and compare with shuffling both counts
within each rebuilt block.

The original threshold was 195 additions, or 115 without the largest
date. We predicted these numbers could fit between listed starts
in the resulting blocks. That failed. Even with unlimited density
there it takes 203 or 126. With ten-second reserves at the outer
edges of each list, the original numbers again suffice with positive
call durations and 2 ms clearance.

At 195, some rebuilt block must contain a complete list whose
original labels are all identical. That block must change labels
exactly once and have at least 14 consecutive missing starts of the
other label **at the beginning or the end**. They cannot be spread
across different positions. This holds even with arbitrarily dense
additions and entirely unlisted blocks. The corresponding 20 at
115 are also necessary and attainable. More errors or changed
labels need separate checks.

An audit could target the edges of these one-label lists. Establish
whether the recordings continue and independently check the source
and coverage there. [#4224](https://github.com/DenisSergeevitch/whales2human/pull/4224)
left block ends unchecked. [Surface gaps](deaf-surface.md) can hide
whole exchanges. The [joining guide](joining-summary.md) and
[#4275](https://github.com/DenisSergeevitch/whales2human/pull/4275)
also warn that excess changes alone cannot demonstrate turn-taking.
