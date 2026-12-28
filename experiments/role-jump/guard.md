# Independent transfer roster audit

[Rebuilding](guard.py) the [parent selection](../tempo-merge/plan.md) from both original tables yields 2,789 linked calls in 144 cells. Of 24 eligible groups (1,905 calls), 13 date winners account for 1,582 calls. The other 11 groups supply 323 calls from seven types, six tags, six dates and six recording units.

| Test date | Groups | Calls | Consecutive pairs | Focal changes |
|---|---:|---:|---:|---:|
| 2014-04-16 | 2 | 42 | 40 | 4 |
| 2015-03-02 | 4 | 162 | 158 | 35 |
| 2015-03-26 | 1 | 36 | 35 | 15 |
| 2015-04-01 | 1 | 24 | 23 | 13 |
| 2016-04-12 | 2 | 39 | 37 | 9 |
| 2016-05-12 | 1 | 20 | 19 | 1 |
| Total | 11 | 323 | 312 | 77 |

Four groups contain types absent from their training fold, with 38 changes in 98 pairs. Seven groups have types present in training, with 39 in 214. April 1 also excludes March 31 from training.

Across all 1,905 eligible calls neither export reuses a line or repeats a complete trimmed row. No [#3074](../../tools/coda-pairs.md) edge has both ends inside this union, so no test pair is dropped. No exact S01 interval vector repeats, even ignoring tag and onset. Training and test tags are disjoint within each fold. These checks cannot rule out differently annotated duplicates, shared animals or selection effects. March 2 alone supplies 158 of 312 pairs.

Run `python -IB experiments/role-jump/guard.py s19a.csv DominicaCodas.csv` with the [pinned Dominica inputs and credits](../tempo-merge/plan.md#pinned-inputs-and-roster). The [audit plan](guard-plan.md) uses the same familiar dates as the [transfer test](transfer-plan.md).
