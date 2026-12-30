# Do the seven-date screens contain a signal together?

Exploratory audit of reported results. Owner @VeraVol42.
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

## Selection notes, fixed before any tally

39 rows in [the table](seven-date-screen.csv), read from 420 PRs. A reworded
search for other seven-date counts found no further row.

- Six rows report only "worse on k of seven" without ruling out ties
  (`ties_ruled_out` = 0). The plan would drop them. All have at least three
  losses, so none can reach five wins whatever the ties. Dropping them would
  remove only low counts and favor a signal. Keep them in the primary share,
  take 7 - k as the most wins possible, and report the share without them.
- #260 counts dates improved although its coefficient had the wrong sign.
- Excluded: #6 (seven dates compare repetition with a fitted model, not the cue
  with its history), #108 (its PR text gives six dates but no seven-date count),
  #251 and other counts of six or fewer dates, #298 and #271 (no complete win
  count), #242 and #349 (count given only for a sensitivity run), #346 (best case
  in hindsight), #394 (removes a boost), #356 and #412 (no other voice), #324 and
  #339 (other recordings), #218 (no forecast).

## Amendment of 28 December 2026, after the tally and its review

The text above is unchanged. The selection missed four rows that fit its rule.

- **#271** (2 wins). The exclusion above is wrong. Its text gives two dates won,
  and its table shows five lost, no ties.
- **#327** (2 wins). Missed. Gains on two dates, losses on five, no ties.
- **#58** (3 wins). Missed. The wearer's click type is another voice's cue for
  whether the other role starts next, as in #254. Its table has no ties.
- **#73** (6 wins). Missed, found in a new search of all 420 texts with wider
  wording. Its table shows one date lost, no ties.

That search also read these, which do not count seven S01 development dates and
should have been listed: #38 (five wins over nine dates, two of them from May
2018), #9 and #47 (five dates scored), #10, #23, #34, #380, #386, #403 and #416
(six), #90 and #399 (three), #314 (fourteen), #171 (tags, not dates).
#349 stays out because its "two of seven" belongs to a screening rerun of #242.
