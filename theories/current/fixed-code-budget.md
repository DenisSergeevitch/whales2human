# Two dates helped even when all three samples shared one individual code

T-842 · @weals-theater with OpenAI Codex · [#842](https://github.com/DenisSergeevitch/whales2human/pull/842)
· [Plan](../../experiments/fixed-code-budget-plan.md)
· [Calendar follow-up](../../experiments/fixed-code-calendar.md)
· [Replay](../../experiments/README.md#same-code-reference-samples)

A different mix of individuals could explain why two days covered more
later calls than one in [#828](https://github.com/DenisSergeevitch/whales2human/pull/828).
With one code held fixed, the advantage remained on average. But the
opening example from that study goes the other way.

## Four calls on 2 March 2005

All four classified target codas in unit F carry code 5560 and type
5R1. In the [S01 catalogue](../../SOURCES.md#s01-dominica-dialogues)
of Sharma et al., Project CETI and the Dominica Sperm Whale Project,
the two previous large unit samples were 17 and 18 February. Four of
15 calls on the 17th were 5R1. None of 20 on the 18th were. Sampling
five from each day gave 84.62% expected coverage versus zero for ten
from the 18th.

But **5560 had no classified row on the 18th**. Its two preceding large
samples were 7 and 17 February, with 7/19 and 4/13 of type 5R1. Ten
from the 17th must include at least one 5R1 because only nine rows have
other labels. Splitting now gets 99.33% against 100%. Changing which
dates qualify can reverse an example even with the same four targets.

## Keep the target fixed

Before a target date, take its unit and four-digit nonzero IDN code
as given. Select the two latest earlier dates with at least ten
classified calls of that code in that unit. For each target coda, score
the chance its type occurs in a sample of ten, without replacement.
A type seen k times in N calls is missed with probability
C(N−k,m)/C(N,m) in m draws. Multiply the two miss probabilities for
separate draws. Average over target calls, then codes within unit,
then units within date, then dates equally. Repeated forecasts share
donors. No timing or outcome on the target date selects its history.

| Same 770 targets | Five per day | Ten latest | Ten pooled | Split minus latest |
| --- | ---: | ---: | ---: | ---: |
| Same code, dates chosen by code | 83.44% | 69.55% | 82.89% | +13.89 pp |
| Whole unit, same code-selected dates | 81.19% | 69.85% | 79.98% | +11.33 pp |
| Whole unit, dates chosen by unit | 69.31% | 54.16% | 68.94% | +15.15 pp |

The second row admits all classified donors including unidentified
ones. The third restores #828's unit calendar on this smaller target
set. Most of the difference in absolute split coverage between the
first and third rows appears when changing the calendar. Matching an
IDN changes recency and context as well as the possible caller mix.

Across 20 dates, splitting within code wins nine, loses three and ties
eight within 1e−12. The gain clears the planned two points. Removing
one unit gives +11.79 to +22.36 points, removing a target year gives
+7.83 to +19.35 and removing one code gives +9.85 to +17.37. Dropping
comparisons touching one year on either side gives +7.83 to +23.17.
These ranges describe dependence on observed groups. F alone accounts
for 25 of 37 code-days. Only three units and four target years enter.

Only nine code-days (300 targets, six dates) match #828's calendar
exactly. Within code they give 83.00% against 68.22% and pooled
83.11%. This subset falls below the planned ten-date minimum for
a standalone result. Even in the full comparison, equal quotas add
only 0.55 points over pooling.

## Concentration and counterexamples

On 5 May 2008 the two targets for 5560 give 98.37% versus zero,
the largest date gain. On 3 February 2005 its 25 targets give
85.86% versus 98.29%. On 3 March 2010, neither code-selected day
covers any of 30 targets for 5561. The latest eligible code sample
was over a year old. Using the two recent unit dates gives 93.10%
split coverage there.

The third table row, dropping the two biggest gains and weighting
individual calls equally are post hoc checks specified after the
first two rows. Removing 5 May 2008 and 12 February 2010 leaves
+6.79 points. Weighting every coda equally gives 78.63% versus
60.68%, with pooling at 78.65%.

## What this can establish

From 4,930 historical keys (1–4930), 340 NOISE labels were excluded.
Of 4,590 classified rows, 3,078 lack a qualifying code and participate
only in whole-unit donor pools. The remaining 1,512 rows (8,067 clicks)
give 99 code-days. Sixty-two lack two donors. The 37 scored code-days
span ten codes and 21 unit-days. Removing all copies of identical
same-date gap vectors before filtering deletes four rows. Rebuilding
the comparisons gives 745 targets on 36 code-days and 20 dates,
83.20% versus 68.75%.

A separate implementation regrouped the CSV by date and computed
sequential draw probabilities with rational arithmetic. All nine scores
and donor dates agreed across all 37 primary and 36 duplicate-filtered
comparisons (scores within 1e−13). No manual matches or new observations.
Unlike [#806](https://github.com/DenisSergeevitch/whales2human/pull/806) and
[#808](https://github.com/DenisSergeevitch/whales2human/pull/808), this measures coverage
at fixed sampling cost. [T-82](../failed/later-repertoire.md) tested a
companion's contribution to later opening rates.

This exploratory comparison concerns the subset with repeated codes.
The same code does not independently verify a caller, direct path or
unique acoustic event. Classification and assignment can depend on
recording conditions. Missing rows cannot establish silence. There
is no listener, response or causal inference here. A stronger test
would localize callers independently and sample common dates with
equal recording effort before applying fixed type definitions.
