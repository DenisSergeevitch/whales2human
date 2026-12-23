# T-551 · Attempts to explain the result

Owner @KarimovDev. The [first plan](turn-timing-plan.md) has been scored.
The later window won 12/31 comparisons on six dates, 27.14% weighting
dates equally. With the timing bit, flagged forecast error went from
1.927617 to 1.926051°/s, with the opposite coefficient sign to the
prediction. The rule failed. These exploratory checks cannot promote it.

1. **Is the long-gap exception special?** At gaps of at least four seconds,
   the first window ends by the arrival and the later one won 6/10 times.
   Repeat the planned gap rotations within this subset alone. Compare only
   dates with at least two such gaps. If other long delays work as well, a
   later window may suffice. Even a win cannot confirm a new long-gap rule.
2. **Does an excerpt label matter?** S01 rows 514, 529 and 1009 have
   same-tag S19A starts under a shortened REC. Recompute the whole analysis
   joining releases by deployment and exact start instead of exact REC and
   start. Still require unique matches, roles, intervals and all previous
   filters, including identical REC *within* each S01 exchange. Report
   changes to counts and scores. Never combine the two versions.
3. **Can a future mark veto a forecast?** A previous annotated coda's
   final click could in principle fall after a grid decision. Censor
   overlapping-coda checks at the decision and compare all flags. Keep
   retrospective source checks separate from predictors.

The independent calculation will also check the original pair locators,
rates, controls and grid forecasts from the two tables and the sensor files.

## After those checks

Long-only rotations reached the observed score in 11/24 combinations.
The tag join gave 12/34 and worsened flagged error by 0.009881°/s.
Censoring changed zero flags. Neither version changes the decision.

One more dependence check before reporting. As [T-13](../theories/failed/recipient-turn.md)
notes, S19A gives the same wearer ID on March 19 and 26. Together they
supply 19/31 pairs and 25/38 flagged decisions. On the original join,
exclude every date with the held-out wearer's ID from training while
retaining equal date weights for scoring. Also show the paired score
without that wearer. This tests sensitivity to repeated animals only.

## Review revision

[@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/551#pullrequestreview-6438652301)
independently reproduced the counts and asked how far the conclusion travels.
The original decision rule failed on this sample. Keep that decision visible
and narrow the biological wording. Report the exact whole-date bootstrap,
both rotation averages and two summaries of the incoming/own rate ratio.
These are post hoc descriptions of observed data. To check the rule's
limits, compute the probability of tripping its 50% cutoff alone for
independent hypothetical pairs with win probabilities of 60% or 65% at
the observed date sizes. This illustration cannot establish biological power.
