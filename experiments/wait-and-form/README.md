# Reproduce the time and form comparison

[T-4330 result](../../theories/failed/wait-and-form.md) · [Plan](plan.md)
· [Scorer](score.py) · [Independent count](check.py)

The [first commit](https://github.com/ormeilu/whales2human/blob/f761b6fb8c25152fba4c595a99808a0e7c304124/experiments/wait-and-form/plan.md)
and [draft](https://github.com/DenisSergeevitch/whales2human/pull/4330)
preceded data retrieval and scoring. Local commit ff35dbc7d3 clarified
boundaries before scoring. The first run of c8da349611 was recorded
in 3260deb52b before counting all possible controls. No held-out batch.

Use Python 3.10+ (tested with 3.14.6) with xlrd 2.0.2 installed.
Place the 17 original xls files from the [plan](plan.md#one-spent-group)
directly in an external directory. [Public links and hashes](../onset-sources.tsv)
give the exact filenames under S04. Both programs verify hashes and use
the clip durations from @yesetsissenov's [#1647](../missed-codas/recordings.csv).
The [source record](../../SOURCES.md#s04-may-recordings) credits the field
and annotation teams. No separate dataset licence identified. Download
from the authors, keep originals and row-level output local.
Run from the root with DIR replaced by the directory path.

```sh
python3 -I experiments/wait-and-form/score.py DIR
python3 -I experiments/wait-and-form/check.py DIR
```

## Expected counts

| May | Clips | Rows | A rows | Clicks | Candidate clicks | A continues before issue | Busy | B intervening | No B history | No match | Shared click | Issued |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 | 9 | 259 | 128 | 1449 | 464 | 336 | 31 | 58 | 3 | 11 | 1 | 24 |
| 23 | 8 | 140 | 43 | 794 | 155 | 112 | 11 | 18 | 1 | 4 | 0 | 9 |

No malformed rows, B spanning issue, first-start ties, ambiguous
or truncated targets or later cue continuations. All eligibility
decisions rerun with later marks removed and with a B at issue.
The first five columns of each audit line are the label, clip,
cue row, target row or status, and gain over timing. A loss appears
first in sw140a clip 16. The scorer prints joint mean log probabilities
(current vs timing −2.222424 vs −2.209529, −2.521154 vs −2.473955).
The slope column always uses timing at zero tilt. The known contribution
over timing divided by **all issues** is −.006448 and −.041955. The
next four columns bound the total per issue, including unresolved cases.
The one-change extremes add the most adverse or favourable single
replacement to each bound. Drop-one lines show the extrema by column.
The "end" rows omit cues that later continue. No scores change there.

The independent count shares the hash checks, spreadsheet reader and
time rounding. It streams clicks into histories, constructs exact rational
joint probabilities, collapses them by summing masses, checks the
conditional form probabilities by cross multiplication and calculates
the observed gains via odds ratios. Expect 12 and 8 answers,
−.01289526 and −.04719886 nats over timing, 1 and 0 disagreements and
a largest model shift of 1/28 and 3/50. An automatic cleanup briefly
included the first gap in the independent comparison's remaining gaps.
The reference assertions caught it. Restoring the suffix reproduced
the initial results. A three-click case now checks this boundary.

For the additional control check, order candidate times with an opposite
match. Keep the first possible time after each ten-second reservation.
Taking an earlier eligible interval cannot delay the next one. Separately
compare skipping each candidate with taking it plus the best count through
ten seconds before it. Both procedures give two and zero.
