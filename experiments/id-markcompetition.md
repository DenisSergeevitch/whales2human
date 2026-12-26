# The seven-pick search still lost half the original hits without other marks

[Plan 5d67a344e](id-markcompetition-plan.md) · [Code](id_markcompetition.py) · [Windows](id-markcompetition-windows.csv) · [Missed targets](id-markcompetition-misses.csv) · [Extra picks](id-markcompetition-extras.csv) · [Grouped results](id-markcompetition-summary.csv)

**Remote retained 75 of 151 originally correct proposals on intervals
with no additional worksheet marks.** Retention stayed between 42.3%
and 52.5% after dropping each date group, below the 80% screen.
S04 retained 21/43 but all 43 came from May 20. The planned requirement
of two informative groups failed there. No inference across S04 dates.

| Panel, extra entries | Incomplete / windows | Retained / original hits | Errors / search calls |
|---|---:|---:|---:|
| Remote, none |175/306|75/151|109/188|
| Remote, present |78/85|5/40|44/49|
| S04, none |34/113|21/43|24/45|
| S04, present |31/33|0/14|12/12|

Count extra entries in the full worksheet within the rounded search
interval plus 2 ms on each side. Using only the search interval gave
75/151 and 21/44 retained on the two clean subsets. Of 23 Remote date
or filename groups, 16 contributed clean original hits and 12 of these
retained under 80%. S04 May 23 had just one clean window and no
original hit. Entries can be absent even when other impulses are present.
The association with extra entries does not identify a causal effect.

## Why did the greedy search miss a target?

Continue the exact [seven-pick search](id-detecttransfer.md)
ordering beyond seven places. Every missed mark had a local maximum
within 2 ms. Of 472 Remote misses, 340 had a surviving match after the
seventh pick and 132 had every matching peak suppressed. On S04 the
counts were 76 and 44 of 120. For 117 and 27 suppressed misses the
first blocker of the strongest candidate was among the first seven
picks. Merely expanding the pool cannot recover suppressed targets
with this ordering. A target surviving later still needs a selection
rule to replace a spurious pick.

| Incomplete windows | Rank only | Suppression only | Both |
|---|---:|---:|---:|
| Remote all |176|42|35|
| Remote lost original hits |76|22|13|
| Remote issued |97|27|23|
| S04 all |38|17|10|
| S04 lost original hits |21|8|7|
| S04 issued |22|11|3|

Lost and issued subsets overlap. The seven targets correspond to
isolated worksheet entries, while the link audit also includes
non-isolated entries. Within ±2 ms of each unmatched Remote pick,
56 linked uniquely to an extra mark on a target row, four uniquely
to another row, 12 to multiple marks and 400 had no link. S04 had
41, one, one and 77 respectively. Across incomplete issued windows,
27/147 Remote and 9/36 S04 contained at least one uniquely linked
extra pick. Five and one had only ambiguous links, leaving 115 and
26 with no links at all. Unlinked peaks cannot be classified as
noise from this audit. Coincidences and labels are worksheet relations,
without evidence about distinct animals.

## Replay

The script checks the #2247 table and original Remote and S04
worksheets and recordings against SHA-256 digests. First seven picks
match exactly. A second implementation admitting peaks by insertion
between sorted neighbors reproduced miss categories and direct
worksheet counts for every extra pick.

The [detector](id_detecttransfer.py) rebuilds the isolated targets and
search positions in memory from the originals. The audit rereads the
full worksheets for links, including non-isolated marks. The misses
table identifies each target by chronological position in its window
(1–7). Extra picks use admission rank (1–7), with link type and count.
Blockers use admission rank. No table exports sample positions.
The window start is an index into the isolated list, starting at zero.

In the privacy replay, all 537 reference lists and seven-pick lists
matched the earlier calculation exactly. Both sets of 592 records
(misses and extras) kept every shared field unchanged. Window and
summary tables were byte-identical.

The summary uses extra_count for padded bounds and inside_count for
unextended bounds. Tested with Python 3.11+, NumPy 2.3.5, SoundFile
0.13.1, SciPy 1.17.1 and xlrd 2.0.2.

```bash
set -eo pipefail
python3 -IB experiments/id_detecttransfer.py ../inputs experiments
python3 -IB experiments/id_markcompetition.py ../inputs
git diff --exit-code -- experiments/id-markcompetition-*.csv
```
