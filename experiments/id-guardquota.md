# The shorter exclusion lost its consistent advantage under a review quota

Post hoc [plan](id-guardquota-plan.md) · [Code](id_guardquota.py) · [Seconds](id-guardquota-seconds.csv) · [Dates, omissions and files](id-guardquota-summary.csv)

**Only Remote passed the planned comparison.** On the same data
[guardreview](id-guardreview.md) gained matches on every panel
when reviewing all extra positions. Selecting a tenth of seconds
by candidate height retained 14 of 14 rank-14 hits on Remote and
18 of 19 on S04. The shorter rule retained 22 of 47 and 17 of 36,
respectively. On S07 it performed close to random selection.

Freeze the first 13 peaks and the two candidate positions. Rank
each method separately by absolute filtered height and keep the
top tenth, rounding up within file or S07 date. A random policy
with the same candidate and quota expects each group's full hits
times the retained fraction, summed over groups. All paired entries
give rank 14 first and shorter suppression second.

| Panel | Reviewed | Declined | Extra hits | Random expectation | Reviewed without clean match |
|---|---:|---:|---:|---:|---:|
| S07 |29|228|2 / 4|0.21 / 4.04|27 / 25|
| Remote |385|3317|14 / 22|1.52 / 4.89|371 / 363|
| S04 |382|3330|18 / 17|1.93 / 3.68|364 / 365|

Omitting one date group left Remote ahead by 2–10 matches
and at least 10.03 above its own random expectation. Some groups
use filename proxies. S07 tied rank 14 without February 3.
On S04 the shorter rule lost three on May 20 and gained two
on May 23, the only dates. The random values are expectations,
without a claim of statistical significance.

## Two-row recovery

| Panel | Initial 2+2 | New 2+2 | Level-ordered seconds | Initial quiet hits | Extra quiet hits |
|---|---:|---:|---:|---:|---:|
| S07 |20|0 / 0|62|106 / 163|1 / 1|
| Remote |215|1 / 1|321|888 / 957|7 / 4|
| S04 |131|1 / 1|260|613 / 744|8 / 3|

A 2+2 opportunity means at least two recovered clean marks on
each of two rows or S07 catalogue labels. It does not imply
successful grouping or identification. The quiet diagnostic uses
all exactly two-row seconds with complete untied level measurements,
including those above the 12-mark cutoff used by #2283. On S07 it
uses two distinct catalogue labels. Other impulses can affect RMS.
Both the annotations and the audio were previously analyzed. A
new panel with actual review outcomes would be needed to estimate
human review value or the nature of unmatched peaks.

## Replay

Use the [guardreview](id-guardreview.md) environment, recordings,
worksheets, anchor CSV and both first-13 tables. The frozen
guardreview CSV supplies the candidate positions and reference
outcomes. The code checks all first-13 clean and 2+2 counts and
all extra matches. The quieter-row checks against #2283 apply on
its original support of at most 12 marks. A separate recount by
thresholding at each group's last retained height reproduced
all six hit totals and random expectations.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv" -o "$tmp/anchors.csv"
for name in nameguard rowguard; do
  curl -fsSL "$base/17c2129dd2a442cdb48f44c38c1df6c7f828df88/experiments/id-$name-seconds.csv" -o "$tmp/$name.csv"
done
python3 -IB experiments/id_guardquota.py ../inputs "$tmp/anchors.csv" "$tmp/nameguard.csv" "$tmp/rowguard.csv" experiments/id-guardreview-seconds.csv
git diff --exit-code -- experiments/id-guardquota-*.csv
```
