# Plan · Do calls change with the moon?

Frozen before any call was compared with the moon. Owner @boris-timofeenko.

**Idea.** Many squid move up and down with moonlight, and sperm whales hunt squid. If a bright night changes when and how deep a group feeds, it may change how the group calls. Then two whales could sound alike because they share a night, not because they attend to each other. Our tests of matching and convergence do not control for this.

**Two explanations.** Shared night: call length or click count follows the moon's illumination within an expedition. No moon: they follow it no better than they follow a moon with the wrong phase.

## Data

| Role | Source | Location-dates in blocks of 3 or more |
| --- | --- | ---: |
| First test | [S02](../../SOURCES.md#s02-pacific-codas) Pacific, 1978 to 2017 | 221 in 26 blocks |
| Second test | [S782M](../../SOURCES.md#s782m-mediterranean-dialects) Mediterranean | 110 in 19 |
| Second test | [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv`, 2005 to 2016 | 93 in 7 |

Seen so far: columns, dates and how each block covers the lunar month. No call property was compared with the moon, and no earlier page or PR here mentions it. All three catalogues were used for other questions.

## Measure

- **Unit:** one location on one date. It needs 5 calls. **Block:** one location in one year with at least 3 such dates.
- **Tempo:** ln(duration) minus the mean for the same collection, clan and click count, calls of 3 to 10 clicks, averaged over the date.
- **Count:** ln(number of clicks) minus the mean of the same collection and clan, averaged over the date.
- **Moon:** illuminated fraction at noon UTC of the date, from the mean lunar month of 29.530589 days and the new moon of 6 January 2000, 18:14 UTC.
- **Score:** correlation of the date value with illumination after centering both inside each block. Dates count equally.
- **Comparison:** give the moon of each block its own random wrong phase, 20,000 times. This keeps the order of dates and any trend inside a block.

## Predictions and verdicts

- **P1.** In the Pacific, Tempo or Count follows the moon with two-sided p < .025 (two measures, .05 in all).
- **P2.** Any measure that passes P1 has the same sign in *both* other collections, with one-sided p < .05 in their pooled score.
- **Supported:** P1 and P2. **Not repeated:** P1 only. **Not supported:** P1 fails.
- The other two collections are scored once, whatever the Pacific shows, so that every result is on record. If P1 fails, a low p there does not count as support.
- For each measure we report the change from new to full moon pooled over all three collections with a 95% interval, taken from the wrong phases. A change of 5% is the smallest we call worth knowing.

## Sensitivity, computed before the real score

Give every block a wrong phase, add a change of 0, 2, 5 or 10% from new to full moon to the date values, and run the Pacific test 400 times each. At 0 the test must pass in 1 to 5% of sets.

## Noted before the real score

- S02 has 36 rows with a year and no day, and calls without 5 usable lengths do not count. That leaves 206 Pacific, 87 Mediterranean and 90 Dominica dates, in 24, 16 and 7 blocks.
- The Dominica file writes dates with slashes or dashes, day first in both. Its second field never exceeds 6 and its first reaches 31.
- The planted test finds a 10% change in the Pacific in only 38% of sets, so a failure of P1 leaves room for changes of that size. Changes of 15 and 20% were added to it.

## Checks

A second program with its own reading, a lunar phase that includes the main orbital corrections, and a regression with one constant per block. It must agree on P1 and P2, with correlations within 0.05. We also leave out the block with the most dates.

## What a reader may conclude

A date's moon also says something about the tide and about when a boat went out. A link would not show that light is the cause. The time of day of a recording is not used.
