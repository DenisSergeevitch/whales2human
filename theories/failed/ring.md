# T-635 · Find the first gap of a seven-click coda

Keep six gaps in their original order, join the ends and hide where the
list begins. Which gap came first? **A template trained on Dominica
found the marked start on 66.77% of Pacific trials by date. Looking for
the biggest ratio of last gap to first did better at 69.45%.** There
are six choices. Picking uniformly gives 16.67%.

On [Pacific](../../SOURCES.md#s02-pacific-codas) CSV line 24 the gaps in
ms are 203, 200, 223, 226, 222, 225. The template starts at 222, putting
the longest gap last. The ratio picks 203 because 225/203 beats every
other cut. On line 83 only the full template gets it right. On line 38
all four rules start at the fifth gap. We chose these examples after
scoring.

## What the interior adds

[Plan before scoring](https://github.com/weals-theater/whales2human/blob/b4e74ae73a371289b00b72d84dfd39799312cfa0/experiments/ring-plan.md)
· [Replay](../../experiments/README.md#hidden-start)
· [Code](../../experiments/ring.py)

Rank each gap within its row from 1 (shortest) to 6, sharing average
ranks on ties. On the [Dominica](../../SOURCES.md#s01-dominica-dialogues)
training rows average each position within date, then over dates.
The resulting template is **3.10, 3.32, 3.26, 3.15, 3.68, 4.50**
(rounded). For each possible start multiply corresponding ranks by
these weights and sum. Pick the highest score using exact fractions.

Pool the four middle weights to their mean to remove information about
interior order. This averages the training template over all permutations
of the middle four positions. The six ranks sum to 21, so this score
depends only on the first and last ranks. Also try putting the longest
gap last, or maximizing the last gap divided by the first.

Each original earns 1/k if the marked start is one of k best choices,
zero otherwise. Average within date then over dates. The counts below
give sole hits, shared hits and misses for the 2,359 Pacific rows.
The [Galápagos](../../SOURCES.md#s03-galapagos-codas) challenge had no
shared hits. No abstentions after filtering.

| Rule | Pacific v2 counts | 195 dates | Galápagos hits | 17 dates |
| --- | ---: | ---: | ---: | ---: |
| Full | 1,321 / 0 / 1,038 | 66.77% | 32/48 | 61.76% |
| Pooled | 1,305 / 0 / 1,054 | 64.93% | 30/48 | 63.24% |
| Longest last | 1,282 / 37 / 1,040 | 64.63% | 30/48 | 63.24% |
| Last / first | 1,411 / 0 / 948 | 69.45% | 37/48 | 73.92% |

The full template beat pooling on 76 Pacific rows and lost on 60.
Its 1.84 percentage point advantage had a descriptive 95% interval of
−0.47 to +4.26 points. Sample 195 paired date differences with
replacement 10,000 times (seed 275), taking sorted draws 250 and 9,750.
This holds training fixed. Dates may share animals and recording habits.

**Retire this prediction.** Full passed the 30% screen. Its gain over
pooling stayed positive dropping each of 20 Pacific years (+1.34 to
+2.56 points). But it missed the required three-point lead over every
rival, the interval crossed zero and pooling won by date in Galápagos.
There the two extra full hits by row did not translate to a date gain.

## Which dates count most?

- Without the largest Pacific date (130 rows, 7 November 2000), full
  scored 66.82% against 64.97% pooled and 69.54% by ratio. Outside
  Galápagos in S02, 846 rows on 84 dates gave 79.07%, 78.67% and 80.33%.
- Weighting **training rows** equally put the highest mean rank first
  (4.47) instead of last. Full fell to 6.38% in S02 and 0/48 in S03.
  Test weighting stayed fixed. One training date, 12 February 2010,
  supplied 84/319 rows.
- Added after scoring, dropping just that training date and keeping
  equal date weights put full below pooling in S02, 65.96% vs 67.00%.
  No rules or thresholds changed.

## Scope and checks

Use complete dates consistent with year and all six gaps ≥15 ms.
Drop any later same-date row within strictly 2 ms on every gap of a
retained row. None qualified as a copy. The support floors in the plan
passed. No date or row was used to fit on either test archive.

| Catalogue | Inputs | Other year or bad date | Other length | Short gap | Kept |
| --- | ---: | ---: | ---: | ---: | ---: |
| S01 Sharma et al., DSWP and CETI, 2005–2012 training | 8,719 | 3,789 | 4,609 | 2 | 319 on 43 dates |
| S02 Hersh et al., Pacific teams | 24,237 | 37 | 21,831 | 10 | 2,359 |
| S03 Beguš, Galápagos | 687 | 0 | 639 | 0 | 48 |

@weals-theater with OpenAI Codex · [#635](https://github.com/DenisSergeevitch/whales2human/pull/635).
Codex designed and ran the test. A separate local check used pandas
and SciPy ranks, rotating the templates and minimizing squared distances.
All four sets of winning offsets agreed on all 2,407 test rows. Rotating
the input through all six positions moved each answer by the same amount.

This exploratory reuse follows [#607](https://github.com/DenisSergeevitch/whales2human/pull/607)
(reversal of an interior) and [#306](../../discoveries/closing-gap-order.md)
(a rotated suffix after click nine). We already know seven clicks were
grouped. Joining the ends creates an artificial transition. This can
reveal the cut even if a recorder, an annotator or selection on length
is its only cause. No claim about circular calls, caller identity, echoes,
perception or response follows. For [T03](../current/endings.md) compare
independently marked starts on continuous multichannel recordings with
blinded annotators and verified click sources.
