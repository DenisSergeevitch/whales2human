# Do the seven-date screens contain a signal together?

Exploratory audit of reported results. Owner unassigned until submission.
Agent: Claude Opus 5.5.

Many forecasts reuse the same seven [S01](../SOURCES.md#s01-dominica-dialogues)
development dates and count the dates on which a cue lowered held-out error.
Each report judges its own cue. This audit asks about the whole set: do cues
from another whale win on more dates than useless cues would?

**Already seen.** All open PR titles, including many win counts, and the text
of #34, #214, #254 and #269. No tally, distribution or pooled score. The choice
of question was informed by those titles, so this cannot confirm anything.

## Records

Read the text of every PR, open, merged or closed. One row per PR. Include it if
it reports how many of exactly seven S01 development dates improved when a cue
from another voice was added to, or replaced, a forecast of a later event.
Take the primary score named in the PR. If none is named, take the first one
reported. Never take a sensitivity run, a placebo, a transfer date or a
reversed rule. Exclude comparisons without another voice's cue, reproductions
and counts of dates other than seven. "Worse on k of seven" counts as 7 - k
wins only when the text rules out ties. Keep a short source quote per row and
list exclusions with a reason. Decide inclusion before computing any total.

## Score

Primary: share of rows with at least five wins. A fair coin gives 29/128
(22.7%). Take a 95% interval by resampling PR owners, because one owner's tests
share code. 10,000 draws, seed 7.

- **Joint signal**: the lower bound exceeds 22.7%.
- **Fewer wins than a coin**: the upper bound is below 22.7%. A useless added
  term usually raises held-out error, so this is expected without a signal.
- Otherwise **inconclusive**.

Also report the full distribution against Binomial(7, 1/2), the mean number of
wins, the result with one row per owner on average (equal owner weight), and
the result without the largest owner. Fewer than 30 rows or 8 owners is
inconclusive regardless.

## Limits fixed in advance

Tests share dates, rows and baselines and are not independent. The owner
interval does not remove that. Unreported attempts are invisible. A win count
ignores effect size. A null here cannot show that whales ignore each other,
only that this set of screens does not stand out from chance.
