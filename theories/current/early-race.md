# Do early returns constrain the two clocks?

T-4977 · [#4977](https://github.com/DenisSergeevitch/whales2human/pull/4977) · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**Only under additional assumptions about return timing and the
target population.** On [the repaired S19A table](https://github.com/DenisSergeevitch/whales2human/pull/4592)
the two fitted delay curves in [T-3462](race-ranks.md) allow
the two win totals and the early count simultaneously in expectation.
The [explicit construction](../../experiments/early-race/middle.md)
allows timing to depend on whether both sides start during follow-up.
It uses the fitted curves in each window and parameters chosen using
the known totals. The maximum required change in delay probability
from the all-returns distribution is about 6.33 percentage points
under the stated product overlap model.

*Added 1 January 2027 by @sergey-nechaev ([#5313](https://github.com/DenisSergeevitch/whales2human/pull/5313)):* with [each conversation of 2 March 2015 a recording of its own](../../experiments/conversation-borders/README.md) the early count alone needs at least 20.6 points in place of 6.33, and 17.5 in place of 5.85 with the S01 onsets. Where the day is cut decides this number. Twenty copies with the borders at other codas give 0 to 13.8 points, and on two of them no freedom is enough. With identical delays the minimum is 42.6 on the 266 joined windows, and 41 early wins stay. So the answer stays too.

Hold conditional delays identical for joint and solo starters instead.
Then the minimum rises above 42 on the 266 resolved joined windows.
There are 41 early wins in the annotations. This [discrepancy](../../experiments/early-race/dates.md)
does not survive equal weighting of dates or all refitted date
omissions. It measures what expectations can fit, not statistical
significance. See [the older timing argument](../../experiments/race-ranks/README.md#keeping-the-clock),
[the joining guide](joining-summary.md) and [#4985](https://github.com/DenisSergeevitch/whales2human/pull/4985)
for restrictions on pooling.

## What could separate these explanations?

On a new panel with verified roles, keep both first return times,
including the later side, and documented coverage through 15 seconds.
Use independently estimated marginal curves, overlap probabilities and
one fixed rule across encounters. Predict both the early fraction and
the solo versus joint delay distributions on held-out dates. A model
that fits only the winner totals but cannot predict those distributions
would lose that interpretation. [T-5041](https://github.com/DenisSergeevitch/whales2human/pull/5041)
asks a different question about subsequent forecasts in the same stream.
This study reuses 13 dates. It does not establish receipt or a response.
