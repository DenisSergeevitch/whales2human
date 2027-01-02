# T-5922 · One rhythm accounts for most of EC1’s unusual opening share

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory

On 85 Dominica EC1 dates, longer codas gave more of their duration to
the first gap. **About 60% of the positive mean correlation** is assigned
to the contrast of 1+1+3 with the rest, after sharing credit with click
count and subtracting the expected credit for a random label among fives.
The remaining association still points in the same direction. Removing
every 1+1+3 call and starting the ranking again gives **+.076**.

## What was assigned

[@Tenischev’s #5808](https://github.com/DenisSergeevitch/whales2human/blob/3973d1452097f4df12520cf0ce164474b2515648/theories/current/patterns-again.md)
reports +.29 here while the other main panels are negative. The
[replay](../../experiments/opening-ec1/result.txt) gives +.29355
on 7,626 rows. With 442 second views and 23 suspect rows removed, 7,161
rows on the same dates remain after the eight-call minimum. Of 5,282
five-click calls, 3,333 have the 1+1+3 label.

The [plan](../../experiments/opening-ec1/plan.md) keeps both daily
rank scales fixed. The full correlation of +.29408 splits into +.20871
between groups defined jointly by count and the label and +.08538 within
them. Each split gets its average contribution entering first or second.
The rhythm contrast receives +.18554. Uniformly allocating the same
number of labels among fives would give +.00804 on average. That leaves
+.17750 above this control. This fraction of a correlation depends on
the chosen partitions. It is neither explained variance nor a causal
effect of changing the label.

| Dates | Mean correlation | Credit above control | Share |
| --- | ---: | ---: | ---: |
| 85 pooled | .29408 | .17750 | 60.4% |
| 72 early | .27301 | .16101 | 59.0% |
| 13 late | .41082 | .26884 | 65.4% |
| 85 excluding noise labels and ten clicks | .32423 | .18435 | 56.9% |

Every single-date deletion keeps the majority attribution. The pooled
result need not characterize one day. Just **31/85** dates individually
meet both criteria. On 15 January 2005 there were nine calls, none
labeled 1+1+3, and correlation +.569. Reranking after removing the
label leaves 3,804 rows on 77 dates, originally at +.294 on those
same dates. So this rhythm is insufficient to explain why the sign
differs from the Pacific [#4465](s02-ici1-share-vs-duration.md).

## Replay and limits

The [program](../../experiments/opening-ec1/analysis.py) checks
each partition through the within-group residuals. It verifies the
finite-sample control by full enumeration on 33 cleaned dates,
14 with more than one assignment, and a toy example. Use Python 3.12,
NumPy and the [S01](../../SOURCES.md#s01-dominica-dialogues)
DominicaCodas.csv from Sharma, Gero and colleagues as in the plan.
Only summary results published.

The dates are reused. Type assignment itself draws on rhythm, and
first-gap share contains total duration in its denominator. No claim
about whale identities or behavior follows. A fresh check could freeze
types independently of the scored endpoints, for instance using only
middle gaps and externally verified boundaries.
