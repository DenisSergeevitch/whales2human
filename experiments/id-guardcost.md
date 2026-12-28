# The 13-place cap absorbs most newly available S04 matches

Post hoc [plan](id-guardcost-plan.md) · [Code](id_guardcost.py) · [Marks](id-guardcost-marks.csv) · [Seconds](id-guardcost-seconds.csv) · [Files, dates and exclusions](id-guardcost-summary.csv)

Shortening the exclusion from 10 to about 4 ms made additional
matches possible on all three panels. On S04 only 48 of the 146
newly available matches reached rank 13 or better. Meanwhile 60
previous hits fell below the cutoff. Remote had a different cost.
Of its 56 losses, 29 disappeared even in a list with no length limit.

## Exhaust the same candidates at both radii

Each clean mark has a raw candidate in its own second. A blocked
mark has no match after greedy suppression at any depth. A later
match has rank above 13. A hit is in the first 13. Each entry
counts a mark once regardless of which peak matched it.

| Panel | Marks | Blocked → hit | Later → hit | Hit → later | Hit → blocked | Net hits | Blocked → later |
|---|---:|---:|---:|---:|---:|---:|---:|
| S07 |1116|109|1|11|1|+98|83|
| Remote |5618|99|1|27|29|+44|27|
| S04 |4382|48|2|60|1|−11|98|

Every hit lost to complete suppression had its original matching
peak removed by a newly admitted neighbor. A shorter exclusion can
let a strong peak survive that then suppresses a weaker neighbor.
The marks table gives that blocker's rank. Zero rank for a mark
indicates no admitted match. The counts concern annotation coverage.
Unmatched competitors may be real clicks.

## Density

Use the planned split at four clean marks per full second.
Standardize both stratum-specific changes to a common mix with
71.62% of marks in dense seconds. This keeps the sign contrast.

| Panel | Sparse net / marks | Dense net / marks | Sparse per 100 | Dense per 100 | Overall per 100 | Standardized |
|---|---:|---:|---:|---:|---:|---:|
| S07 |+57 / 348|+41 / 768|+16.38|+5.34|+8.78|+8.47|
| Remote |+37 / 1515|+7 / 4103|+2.44|+0.17|+0.78|+0.82|
| S04 |+26 / 1292|−37 / 3090|+2.01|−1.20|−0.25|−0.29|

All 60 S04 displacements were in dense seconds. On Remote
dense seconds accounted for all 27 displacements and 28 of 29
newly blocked hits. Density here depends on annotation and
isolation criteria. Differences within strata could reflect
recording conditions, selection or annotation practice.

The grid covers 173 S07 PCM components, 33 Remote files and
27 S04 files. Single-date omissions left +58 to +98 S07 and
+10 to +55 Remote (nine and 23 date groups, respectively,
including filename proxies). S04 has only two dates. May 20
contributed −12 and May 23 contributed +1. Neither a stable
S04 deficit nor independent replication is established.

## Source handling after review

Following the [annotation review](https://github.com/DenisSergeevitch/whales2human/pull/2316#pullrequestreview-6488677693),
all three panels use a one-based `mark_id` within each file or
component and second, ordered by clean mark time. It replaces the
sample offset. The scripts rebuild Remote and S04 times from the
local hash-checked worksheets. They round times to samples, collapse
duplicate rows, sort all marks, exclude marks with a neighbor within
10 ms even across a second boundary, then group by whole second.
S07 uses its existing unique isolated anchors. None of the four
analyses publishes sample positions or offsets from a reference.

The regenerated [mark table](id-guardcost-marks.csv) has SHA-256
`e52a6a9bc2b411b79d90f352f7aa0fafee4f9cbe6a9dde56dee1a66f2b644573`.
Ordinal substitution preserves all 11,116 classifications and ranks.

## Replay

Use S07 WAV 1–362 and the Remote and S04 audio and worksheets
from #2303. Python 3.11+, NumPy 2.3.5, SciPy 1.17.1, SoundFile
0.13.1 and xlrd 2.0.2. The script checks source hashes, all
7671 pairs of top-13 lists and clean and hit counts per second.
A separate recount matched the original gains and losses for
every second. The frozen tables are checks and grid identifiers.

```bash
set -eo pipefail
python3 -IB experiments/id_guardcost.py ../inputs experiments/id-sharedmarks-anchors.csv experiments/id-nameguard-seconds.csv experiments/id-rowguard-seconds.csv
git diff --exit-code -- experiments/id-guardcost-*.csv
```

## Holding the first 13 fixed

[One extra peak](id-guardreview.md) from the shorter exclusion recovered
more clean marks than rank 14 on each panel. Under a [10% review quota](id-guardquota.md)
only Remote retained a clear advantage. These comparisons concern
mark recovery on the same recordings. They do not measure identity accuracy.

[Disjoint confirmation](id-guardpairbudget.md) is not testable here.
Even before peak selection, none of 32 two-label seconds with both
labels previously enrolled has four clean marks of each label.
