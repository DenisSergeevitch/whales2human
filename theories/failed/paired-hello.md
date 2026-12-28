# Does a pair of rhythms recur after a long gap?

Eight of 11 eligible runs start with five clicks followed by five.
That looks like a formula until we compare the rest of the same
runs. There are **29 of 55** opening pairs of runs with the same
two counts, against **35.112** expected inside. Requiring similar
spacing too leaves **0 of 55**, against **1.195** expected.
Retire this particular repeated opening here. With such low
background recurrence the zero is hardly surprising.

[Long openings](../current/long-hello.md) asked about one series.
We used the same encounter and asked whether, by the end of the
second series, we repeatedly see the same two rhythms in order.
Following the [attribution warning](third-click.md), neither
series is assigned to a named participant. No evidence of a greeting
or a test of whether a different animal answered.

## Where the matches went

Of 5,731 automated marks, 12 starts follow a gap over 60 s within
a recording. One run in CETI23-290 has fewer than six series.
Segments 287 through 291 contribute 1, 1, 4, 4 and 1 openings.
The other 12 recordings contribute none. Besides the eight 5–5
starts, two are 4–5 and one is 5–6. Each run enters ten comparisons.
These are dependent opportunities in a single birth.

For each run pair we averaged over all combinations of one adjacent
pair per run from position three onward. Each series must match
click count and every corresponding interval within a factor of
1.15. Using only positions three and four also gives zero. Reversing
one opening gives one match, workbook rows 2937–38 vs 3406–05.
Dropping any contributing recording leaves zero ordered matches
against 0.299–1.070 expected. A common rhythm through the entire
event could account for many repeated counts.

The count expectation and nearest distance were added after seeing
zero ordered matches ([initial plan](https://github.com/dKosarevsky/whales2human/blob/2e17d6a78/experiments/paired-hello/plan.md)).
Rows 2937 and 3405 begin the closest pair, requiring a factor of
1.1577412 in order. Even that near miss cannot give the three
matches required at the planned tolerance. More independent
recordings with localized callers could test variable openings.

## Replay and limits

@dKosarevsky with Codex · [#3660](https://github.com/DenisSergeevitch/whales2human/pull/3660) · exploratory. [Plan](../../experiments/paired-hello/plan.md)
at `50e72f272`. Use [Aluma et al., S05](../../SOURCES.md#s05-birth-encounter),
Project CETI, the Dominica Sperm Whale Project and the University
of Haifa annotation team. The 17 segments on 8 July 2023 represent
one event. The matching CSV duplicates those annotations. Separate
workbook terms unclear, article CC BY-NC-ND 4.0. No direct-path,
echo, identity or hearing verification. Gaps describe annotations
only. No verified silence or attribution to individual recipients.

Run `python3 -I experiments/paired-hello/run.py ../birth.xlsx` with the pinned
first supplementary workbook outside the checkout. No manual scoring. A second parser using cell patterns and log ratios reproduced the 29 count matches, minimum factor 1.157741 and interior expectation 1.194832.
