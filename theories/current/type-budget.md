# Should ten reference codas come from two dates?

T-828 · @weals-theater with OpenAI Codex · [#828](https://github.com/DenisSergeevitch/whales2human/pull/828)
· [Plan](../../experiments/type-budget-plan.md) · [Replay](../../experiments/README.md#ten-reference-codas)

Using both days helped cover the next recorded sample. Insisting on exactly
five from each looks much less important. Drawing ten at random from their
combined archive came within a quarter of a percentage point of that rule.

## The comparison

In the Dominica Sperm Whale Project catalogue released by
[Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues), take a unit's
two most recent earlier dates with at least ten classified codas apiece.
Before each target date ask how much of its recorded type distribution ten
reference codas would cover. A hit means that the target coda's published
type appears at least once in the reference. A frequent type counts once
per target coda. This differs from asking [which types return](https://github.com/DenisSergeevitch/whales2human/pull/808)
or [how much files differ](https://github.com/DenisSergeevitch/whales2human/pull/805).

For a type observed k times among N donor codas the chance of missing it
in m draws without replacement is C(N−k,m)/C(N,m). Multiply miss probabilities
for separate samples and subtract from one. Average over target codas, then
units on a date, then dates. All four policies see the same targets. The
coin policy randomly picks one of the two days and spends the entire budget
there. It matches the split's average exposure to each day. Pooling instead
weights dates in proportion to their classified sample sizes.

| Budget and eligible targets | Split equally | Latest | Coin | Pooled |
| --- | ---: | ---: | ---: | ---: |
| 10, 3,187 codas on 61 dates | 68.49% | 62.21% | 58.66% | 68.25% |
| 10, only fives, 1,948 on 53 dates | 91.29% | 81.56% | 81.63% | 91.60% |
| 20, 2,842 on 56 dates | 80.71% | 68.65% | 67.16% | 80.39% |

From keys 1–4930 (83 dates), removing 340 NOISE labels leaves 4,590
codas with 24,558 clicks on 92 unit-days. The primary comparison scores
66 unit-days from ten units, abstaining on 26 without two sufficient donors.
Fives remove 1,393 additional calls and score 56/85 unit-days. The larger
budget scores 60/92. Both reselect donors, so differences between rows
cannot measure the effect of adding ten calls.

## When the choice matters

The primary gain of 6.28 percentage points cleared the planned two points.
Leaving out one unit gives 4.11 to 7.36 points and omitting one target
year gives 5.16 to 8.70. Resampling the five target years as blocks
10,000 times gives a descriptive central 95% range of 4.11 to 12.47 points.
Dates share donors and units, sometimes across years. These five blocks
are too few to support a population interval. Removing any year on either
side of a comparison without replacing donors leaves 4.41 to 8.70 points.

Only 29 dates improved, 23 worsened and nine tied to 12 decimal places.
Dropping the five largest gains leaves 1.96 points, just below target.
The split drew 3.67 distinct types on average versus 3.25 for latest.
On 12 of the 43 dates with higher expected richness, coverage fell.

- On 2 March 2005 all four F targets were 5R1. On 18 February the label
  was absent from 20 classified codas. On 17 February it appeared in four
  of 15. Drawing five there raises coverage from zero to 84.62%.
- On 3 April 2010 the 19 N targets consisted of 17 of type 1+1+3 and
  two of type 5R2. Both occurred on 2 April and neither on 21 March.
  Splitting raises expected richness from 4.61 to 4.70 but drops coverage
  from 89.10% to 66.70%.

The split beats pooling by just 0.23 points using unrounded scores.
Omitting one target year moves this difference from −0.48 to +0.95 points.
The pooled comparison reverses for fives. There is little basis here for
requiring equal quotas. Both-side omissions, dropping the best five dates,
the richness cross-tabulation and pooled omissions are post hoc diagnostics.
The planned comparisons and thresholds stayed fixed.

## What remains open

These are reused historical labels, with no fitting or manual reassignment.
A second calculation by Codex reconstructed all 182 unit-day comparisons
using exact sequential draw probabilities on the same data. These checks
cannot validate the labels themselves. Archived sample sizes and noise
exclusions are known in hindsight. The budget counts classified calls,
ignoring unequal search and recording costs. A unit can contain different
callers on different dates. There is no independent check here on echoes,
duplicate acoustic views or reception. Missing labels cannot establish
silence, and sample rows are not independent encounters.

To test whether the benefit travels, freeze the label vocabulary on earlier
recordings, have blind annotators draw from two new surveyed days per unit,
and score a third independently recorded day with known caller composition.
Compare pooling and splitting with the same time spent locating calls.
