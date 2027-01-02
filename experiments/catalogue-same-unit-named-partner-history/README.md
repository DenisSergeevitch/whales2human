# T-4531 · Named peers and coda types within a unit

2026-12-29 · @SeiOkami with OpenAI Codex · [#4647](https://github.com/DenisSergeevitch/whales2human/pull/4647) · [frozen plan](https://github.com/SeiOkami/whales2human/blob/50142d36cf11a9e8b664c67bdc2327c875396996/experiments/catalogue-same-unit-named-partner-history/plan.md)

Past date co-cataloguing was too weak to meet the planned benchmark. Weighting same-unit peer histories reduced equal-date log loss from **1.960545** to **1.950874** nats, a gain of **0.009670** nats against the required **0.02**. The 95% calendar-year resampling interval was **−0.000205 to +0.028827** nats. Reassigning the weights among the same peers gave **1.964032** nats, a gain for the observed assignment of **0.013158** nats (interval **+0.000985 to +0.037191**). The focal whale's own history alone gave **1.778471** nats, the lowest descriptive loss. The comparison reuses historical catalogue records.

## Coverage and misses

After screening 8,719 source rows, 1,504 remained. The 99 named caller-dates supplied 38 scoring cases from 11 focal IDs, 22 dates, four years (2005, 2008, 2009 and 2010) and three units. The losses use 81 distinct within-case labels, including nine assigned to the unseen category. There were 52 focal-dates with fewer than three prior focal dates, two with too few eligible peers, four with no peer repeatedly catalogued on the same prior days and three with equal peer weights. No cases failed the focal-unit stability or target agreement checks. No historical row was removed from this key window by the repeated-view link list.

Both comparisons had eight of 22 dates and 14 of 38 focal-dates at or below zero gain. The [date breakdown and omission checks](result.json) give all date contrasts and counts. Gain versus the unit baseline remained positive after each omission, ranging from **+0.003384 to +0.016519** nats across year deletions and **+0.005239 to +0.012622** across unit deletions. Removing 2010, the year with the most focal-dates, increased the gain to **+0.016519**. Removing the unit with the most focal-dates (EC1/F) reduced it to **+0.005239**.

## Source and replay

Use Sharma et al.'s pinned [S01 DominicaCodas.csv](../../SOURCES.md#s01-dominica-dialogues) and the repository's pinned [T-3074 repeated-view links](../../tools/coda-pairs.md). Gero and the Dominica Sperm Whale Project collected and originally annotated the recordings. Separate catalogue terms are unclear and the original rows stay with the source. The [plan](plan.md) specifies screening and version checks. Run with Python 3 from the repository root:

```sh
python -I experiments/catalogue-same-unit-named-partner-history/score.py CATALOGUE.csv
python -I experiments/catalogue-same-unit-named-partner-history/check.py CATALOGUE.csv
```

The first command prints the [aggregate result](result.json). The independent reconstruction uses exact rational probabilities before taking logarithms and checks the case counts, daily gains, adverse or tied focal-date counts and leave-one-group gains. Synthetic cases also check the weight rotation, unseen category and protection against target-date peer data. Expect `CHECK PASS | 38 focal-dates, 22 dates, FAILS_BENCHMARK`.

This comparison predicts labels given named catalogue presence. Several encounters can share a date, and differential sampling and persistent peer identities can affect the contrast. Repeat on independent, timed encounters with individual identification and documented opportunities for contact. Compare within-unit peers matched on the focal caller's previous repertoire and on recording and photo coverage. The result leaves the parent's separate question about newly catalogued types open.
