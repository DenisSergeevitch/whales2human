# Two extremes improved exact pair recovery but most proposals failed

Local feasibility test. [Plan ee2d12b0e](id-fourreject-plan.md) · [Code](id_fourreject.py) · [Decisions](id-fourreject-seconds.csv) · [Files and date omissions](id-fourreject-summary.csv)

**Scaling the gap failed the two-panel test.** On the two strongest
and two weakest issued peaks it lost one exact quartet on Remote and
gained one on S04 versus the simple gap. Taking extremes rather than
the leading four recovered more exact partitions at either priority,
including after each date-group omission.

Only 37 of 419 Remote and 26 of 444 S04 proposals were exact. The file quotas required 218 and 228 answers, leaving at least 181 and 202 errors even with perfect ranking. The simple gap refused 198 of 382 wrong Remote proposals and 213 of 418 wrong S04 proposals.
Randomly filling each file quota would retain 19.08 and 13.50 exact
groups on average (sum each file’s exact count times its issued fraction).
The simple gap retained 34 and 23. Scaling retained 33 and 24.

| Panel | Quartet | Priority | Issued / refused | Exact | False | Wrong row count | Unmatched or tied | Imbalanced | Wrong pairing | Exact withheld |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Remote |leading|all|419 / 0|12|407|284|33|89|1|0|
| Remote |leading|gap|218 / 201|11|207|155|18|34|0|1|
| Remote |leading|scaled|218 / 201|10|208|159|15|34|0|2|
| Remote |extremes|all|419 / 0|37|382|284|50|48|0|0|
| Remote |extremes|gap|218 / 201|34|184|132|39|13|0|3|
| Remote |extremes|scaled|218 / 201|33|185|138|33|14|0|4|
| S04 |leading|all|444 / 0|4|440|294|50|96|0|0|
| S04 |leading|gap|228 / 216|4|224|151|29|44|0|0|
| S04 |leading|scaled|228 / 216|4|224|150|22|52|0|0|
| S04 |extremes|all|444 / 0|26|418|294|64|60|0|0|
| S04 |extremes|gap|228 / 216|23|205|142|43|20|0|3|
| S04 |extremes|scaled|228 / 216|24|204|139|39|26|0|2|

Every eligible second received at least four raw picks under the
wholebudget cap. Pair the strongest two, then pair ranks 3 and 4 or
the weakest two issued. Within each file retain the ceiling of half
of eligible seconds by the log gap between groups or that gap divided
by summed within-group ranges. The all rows issue every proposal.
Compare to exactly two worksheet rows in the second and require
unique nearest matches within ±2 ms to distinct marks. Assign errors
left to right in the table. A wrong row count may reflect absent
annotations. Rows do not identify animals.

Dropping each Remote date group left 22–33 scaled extreme successes
and 6–10 scaled leading successes. On S04 dropping May 20 left 6
versus 2 and dropping May 23 left 18 versus 2. S04 spans two dates
and some Remote groups are filename proxies. This is reuse of the
same recordings and the fourrecover feasibility counts were known.

## Replay

Use the #2266 recordings, worksheets and [#2291 table](https://github.com/alitsvin/whales2human/blob/a8c184edf17cb7416ec09c8a62aafd1c36eccf96/experiments/id-wholebudget.md), Python 3.11+, NumPy 2.3.5, SciPy 1.17.1,
SoundFile 0.13.1 and xlrd 2.0.2. The script checks source hashes.
Leading quartet eligibility matched the separate fourrecover
calculation on all 863 proposals. A separate label comparison and
file-by-file quota check reproduced the decisions.

```bash
set -eo pipefail
tmp=$(mktemp -d)
curl -fsSL "https://raw.githubusercontent.com/alitsvin/whales2human/a8c184edf17cb7416ec09c8a62aafd1c36eccf96/experiments/id-wholebudget-seconds.csv" -o "$tmp/base.csv"
python3 -IB experiments/id_fourreject.py ../inputs "$tmp/base.csv"
git diff --exit-code -- experiments/id-fourreject-*.csv
```

## Timing transfer

A [second plan](id-fourtime-plan.md) tested whether pair durations and
overlap improved screening of the extreme pairs across corpora.
[The transfer failed](id-fourtime.md). At equal per-file quotas the
timing model retained 24 exact Remote and 25 S04 groups, versus 25
and 22 using levels and 34 and 23 with the simple gap. Probability
error increased on S04.
