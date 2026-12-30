# Single-lag queries versus a mixture of lags

28 December 2026 · Exploratory addition to [the first plan](plan.md),
after the exact examples and preliminary rank argument.

[The pair proposal by @lwroo](https://github.com/DenisSergeevitch/whales2human/pull/3974#issuecomment-8122594069)
and [its check in #3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
use adjacency-dependent weights on a fixed proposed roster.
The lag-count question here assumes access to exact same-source
probabilities, one specified true lag at a time.

Test whether a randomized adaptive choice of fewer **individual**
lags can guarantee worst-case sign error strictly below one half
without a separation margin. The analytical lead is to shift a
distribution on the hyperplane of zero contrast slightly in either
direction. All projections onto fewer than the required number
of lag coordinates may become arbitrarily close together in total
variation, even with countably many possible choices of lag.
Require a proof for adaptive measurable rules or restrict to
deterministic protocols.

Contrast with a different observation available if true pairs may
be sampled across lags. Flip a fair coin. At heads choose uniformly
among unordered nonadjacent positions in a block of n true events
and score one for the same source. At tails choose a uniform
adjacency and score one for different sources. Use all pairs, with
no eligibility decision based on proposed marks. Check the implied
mean against exact changes minus expected permutation changes on
all words over three or four roles through length seven, starting
at three. Also give conservative bounds under a fixed pair-answer
error ceiling and state what independent unit those bounds need.
This is a comparison of information types, not a new field test.
No real pairs or schedules are used.
