# T02 · Does the returning voice copy the other voice's click count?

At the first annotated click of a returning role 1, copying the last
intervening voice got **12/105** lengths right. Repeating role 1's own
previous length got **60/105** right. Both missed 33 times. This retires
one exact-copy rule on annotated returns where the forecasts disagree.
It does not tell us whether the whale replied or whether other cues help.

[T-15](count-copy.md) counted the opening 500 ms. [PR #298](https://github.com/DenisSergeevitch/whales2human/pull/298)
scored absolute error and examined suspected tag release. Here the two
predictions use full prior counts, scored for exact agreement only when
they differ. We did not screen for tag release or disputed cross-tag
credits. This is a label-level sensitivity check on overlapping data.
It cannot show that an individual whale repeats its own count.

## Exploratory sample

[Plan](../../experiments/return-plan.md) fixed locally before scoring,
without a public registration. [Sharma et al. 2024, Project CETI and the
Dominica Sperm Whale Project](../../SOURCES.md#s01-dominica-dialogues), S01.
One tag per development date, no later dates. Sort within REC by onset,
breaking ties by original row. Treat role 1 as a local label, every other label
as a possible other source. No independent acoustic attribution or hearing
check. We use annotated boundaries as given, not live detection.

Of 2,491 codas in 103 records, 966 were role 1 starts. In order, exclude 82
firsts, 350 without an intervening voice, 69 beyond ten seconds, 198 with
onset ties among the three or unfinished calls, and 162 equal predictions.
The 105 scored starts span 30 records and six dates. Records and successive
turns may share animals and context. Independent encounter count unknown.

| Date | Tag | Starts scored | Other correct | Own correct |
| --- | --- | ---: | ---: | ---: |
| 2014-04-16 | sw106a | 9 | 1 | 5 |
| 2014-04-24 | sw114b | 0 | 0 | 0 |
| 2014-04-29 | sw119a | 1 | 1 | 0 |
| 2015-03-02 | sw061b | 69 | 6 | 39 |
| 2015-03-19 | sw078a | 8 | 1 | 4 |
| 2015-03-26 | sw085a | 13 | 2 | 8 |
| 2015-03-31 | sw090a | 5 | 1 | 4 |

Other minus own was −45.7 percentage points, ranging from −47.1 to −41.7
when omitting one date. This is sensitivity, not a confidence interval.
Without March 2 the score was 6 vs 21 of 36. S01 rows 3416, 3418, 3419
(header is row 1) show a counterexample to persistence: 3, 5, 5.
Rows 46, 47, 48 show both rules missing: 19, 4, 17.

## Challenge and reproduction

In 22 records with multiple eligible returns, the actual other voice scored
10/97 vs 11.68 expected over all nonzero within-record rotations. This
descriptive control preserves the local count distribution but a shifted
prediction can agree with role 1's previous count. It is not a test of
independence. A separate recount paired consecutive role 1 indices and
averaged every off-diagonal match within each record, reproducing both
scores and the control. Post hoc, removing all three records with any
tied onset left 8 vs 54 of 94.

Use the [original S01 download](../../experiments/README.md#start-with-one-file).
Run from the root with Python 3.12:

    python3 -I experiments/return_length.py "$D/S01/sperm-whale-dialogues.csv"

Each case prints REC, three source row numbers (role 1, other, return),
then their click counts. Add --exclude-tied-records for the sensitivity run.
No original data are bundled. On unseen independently assigned pairs, test
whether the other count improves a model of role 1's own history and
local repertoire, with recording coverage and movement measured separately.
