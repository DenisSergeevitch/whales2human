# Incomplete peak sets accompanied every lost correct grouping

[Plan](id-detecttransfer-plan.md) · [Code](id_detecttransfer.py) · [Per-window decisions](id-detecttransfer-decisions.csv) · [Totals, files, date groups and omissions](id-detecttransfer-summary.csv)

**The search failed both planned requirements on each panel.**
It preserved 80/191 (41.9%) original exact proposals on Remote and
21/57 (36.8%) on S04, below 80%. Errors among issued proposals reached
153/237 (64.6%) and 36/57 (63.2%), above 10%. All 111 and 36 lost
exact proposals lacked at least one of the original marks. No complete
set lost a previously exact proposal to refusal or wrong grouping.
This priority rule assigns incomplete sets first even when other
mechanisms could contribute. The dominance criterion held after every
date-group omission.

| Input | Remote exact / calls | Original exact retained | S04 exact / calls | Original exact retained |
|---|---:|---:|---:|---:|
| Supplied |191/221|191|57/60|57|
| Search |84/237|80|21/57|21|
| Restore misses |194/225|186|56/60|56|
| Local time hint |193/223|186|57/61|56|

Remote search gained four exact proposals. Of its 153 errors, 147 were
incomplete sets and six were issued on complete sets. S04 had only
incomplete-set errors. Calls in windows originally from a single row
rose from 11 to 22 on Remote and fell from three to one on S04.
Peaks outside the target set may represent real sounds. The errors
refer strictly to recovery of seven supplied times and their grouping.

## Detection coverage

| Panel | Marks within 2 ms | All seven at 1 / 2 / 4 ms | Double-row marks at 2 ms | Complete doubles at 1 / 2 / 4 ms |
|---|---:|---:|---:|---:|
| Remote |2265/2737|132 / 138 / 165 of 391|1624/1967|94 / 99 / 121 of 281|
| S04 |902/1022|67 / 81 / 90 of 146|494/581|22 / 33 / 41 of 83|

At 2 ms, at least one complete set occurred in 20/31 Remote files,
17/23 date groups and 13/15 S04 files across both dates. Correct
search proposals occurred in 13 Remote files (11 groups) and six
S04 files on **one date**. May 20 had 56 of 57 original correct
proposals and all 21 search successes. May 23 had one original
success and no search successes in one proposal. Remote date groups
include filename proxies. Leaving one group out, Remote retained
34.9–44.6% and search precision ranged from 28.9 to 38.2%. Leaving
one file out gave 34.9–44.4% retention on Remote and 33.3–39.6%
on S04. These panels were studied repeatedly. File counts do not
establish independent encounters.

## What changes when given timing hints?

Transfer [#2175](https://github.com/DenisSergeevitch/whales2human/pull/2175)
from S07 to the original unclipped [#2167](https://github.com/DenisSergeevitch/whales2human/pull/2167)
worksheet windows. Supply the count and approximate endpoints, rank
absolute local peaks in the 3–20 kHz band, greedily enforce >10 ms
separation and use the original opposite-panel model on raw cuts.
Count exact recovery only for full two-row sets with the right
partition. See the plan for tolerances and constants. The model
receives no time or label features. Original scores agree within
1e-10. A separate successive-maximum implementation reproduced
all search and hinted picks.

Restoring misses uses supplied times for missed marks and detected
times for matched marks. The separate hint selects the strongest
local maximum within 2 ms of each supplied time without suppression.
Every mark had such a maximum. Each diagnostic lost five original
exact proposals on Remote and one on S04, all refusals. Each
diagnostic produced one S04 window with overlapping cuts and no
clipping. Search produced one clipped S04 window, retained as planned.
The CSV columns `marks1/2/4` and `full1/2/4` always report the
unaided search within the given interval, repeated across stages for
comparison. `complete` describes the current stage. None of these
controls establishes caller identity or performance on continuous audio.

## Keeping worksheet times local

The [source review](https://github.com/DenisSergeevitch/whales2human/pull/2247)
prompted removal of the sample positions from every stage, including
search. The script rounds worksheet times to samples, keeps the first
copy of each identical row of marks, sorts the marks within each file
and requires both neighboring gaps, where present, to exceed 10 ms.
The zero-based index `start` selects seven consecutive isolated marks.
The `corpora` iterator reconstructs the reference positions and row
labels locally. The `search` function derives the other three sets.
No stage exports these positions.

All 2,148 decision rows matched the prior output byte for byte after
excluding that column. The summary was unchanged. The regenerated
decision table has SHA-256
`56cfe9de45ea270a8e0eb4566bf89eed27416df97bd82ff2762cb8ebe8370738`.

## Reproduce

Use the S04 and Remote audio and worksheets pinned in the repository
manifests, Python 3.11+, NumPy 2.3.5, SciPy 1.17.1, SoundFile 0.13.1
and xlrd 2.0.2. The script verifies file digests and the
[#2167 input](id-partitionrisk-decisions.csv) SHA-256
`b0d8bbde39c0e98d58d412550f45586ab0ccf979ae8b1d7b567ab6b4db7aaf53`.
An older local copy with the filename prefix `2173-` must match
the same digest.

```bash
set -eo pipefail
python3 -IB experiments/id_detecttransfer.py ../inputs experiments
git diff --exit-code -- experiments/id-detecttransfer-*.csv
```
