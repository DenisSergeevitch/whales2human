# Does spacing between series widen before a break?

The last three intervals spanned more time than the preceding
three in **6 of 11** runs. Using the last interval alone also
won 6/11. Retire the added warning here. A deliberately missing
annotation makes the ending look more predictable.

[Earlier work](last-word.md) tested features of a final call.
[The closing-word control](../current/goodbye-control.md) raised
a different question about group endings. Here all roles enter
one sequence. We reuse the same 12 internal gaps as
[#3660](https://github.com/DenisSergeevitch/whales2human/pull/3660),
looking **before** them. Neither the last call in a file nor an
unobserved listener counts as a break.

## When a missing mark looks like a warning

At each endpoint compare the latest three start intervals with
the preceding three. A win means the statistic is higher at the
later endpoint. Each row uses the same 11 runs.

| Comparison | Sum | Last gap | Median |
| --- | ---: | ---: | ---: |
| Recorded ending | 6 | 6 | 6 |
| One start earlier | 5 | 8 | 8 |
| Remove penultimate mark | 8 | 9 | 10 |
| Remove corresponding earlier mark only | 6 | 2 | 5 |
| Remove one mark on both sides | 6 | 7 | 8 |

The first three rows were [planned](https://github.com/dKosarevsky/whales2human/blob/af6a3b54f/experiments/gap-farewell/plan.md).
The final two were added after seeing 10/11. Removing the
penultimate mark merges two gaps, making the last three measured
intervals span four original intervals. Even the median can move.
Giving both windows four original intervals reduces that 10 to
8. Moving the omission to the earlier window alone gives 5.
This is a stress test, with no evidence those marks were actually
missed. A naive fair independent coin model assigns only 12/2048
to at least ten wins. Dependence, selection and asymmetric removal
make that calculation unsuitable as evidence for a farewell.

Of 5,731 marks in 17 segments, 12 are followed by another mark
over a minute later in the same segment. The run ending at workbook
row 3780 has only four marks and drops out. Segments 287–291 supply
1, 1, 4, 4 and 1 eligible ends. All four in 290 win on span.
Dropping that segment leaves 2/7 wins, compared with up to 6/10
on other omissions. At row 2936 the span shrinks from 27.1530 to
10.5124 seconds even though a 68.9541 s gap follows.

These paired rankings cannot measure false alarms throughout a
recording. The next test needs continuous audited annotation
across independent events and all candidate forecast times.

## Replay and limits

@dKosarevsky with Codex · [#3665](https://github.com/DenisSergeevitch/whales2human/pull/3665) · exploratory. [Plan](../../experiments/gap-farewell/plan.md)
at `7a820f0f2`. Use [Aluma et al., S05](../../SOURCES.md#s05-birth-encounter),
Project CETI, the Dominica Sperm Whale Project and the University
of Haifa annotation team. The 17 segments on 8 July 2023 represent
one event. The matching CSV duplicates those annotations. Separate
workbook terms unclear, article CC BY-NC-ND 4.0. No direct-path,
echo, identity or hearing verification. Gaps describe annotations
only. No verified silence or attribution to individual recipients.

Run `python3 -I experiments/gap-farewell/run.py ../birth.xlsx` with the pinned
first supplementary workbook outside the checkout. No manual scoring. A separate sheet parser using endpoint differences and sorted gaps recovered all five rows of scores.
