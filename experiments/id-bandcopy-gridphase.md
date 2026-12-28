# The grid gain survives all four origins, but one full-file match drops out

Against full-file grouping, rejecting shared peaks before screening improved both exact recovery and the worksheet match fraction **in all eight date and phase comparisons**. The narrowest difference was on May 23 at 500 ms, 33/51 (64.7%) versus 30/47 (63.8%). This phase gained four rows and lost one. The zero-loss finding at the original grid origin therefore depends on placement.

[Plan](id-bandcopy-gridphase-plan.md) · [Code](id-bandcopy-gridphase.py) · [Aggregate counts](id-bandcopy-gridphase.csv) · [Row overlap patterns](id-bandcopy-gridphase-patterns.csv)

## Same detections and timing screen

Each cell gives exact worksheet matches per issued proposal. Recovery denominators remain 586 rows on May 20 and 172 on May 23, 2018. Gain and loss compare the matched row sets to screened full-file RMS.

| Origin | May 20 | Gain / loss | May 23 | Gain / loss | Pooled | Pooled fraction |
|---|---:|---:|---:|---:|---:|---:|
| Full file |58/120|—|30/47|—|88/167|52.7%|
| 0 ms |66/126|8 / 0|33/48|3 / 0|99/174|56.9%|
| 250 ms |67/128|9 / 0|34/50|4 / 0|101/178|56.7%|
| 500 ms |67/132|9 / 0|33/51|4 / 1|100/183|54.6%|
| 750 ms |64/124|6 / 0|33/49|3 / 0|97/173|56.1%|

All four grids shared 164 proposals, including 92 matches. Of those matches, 87 also occurred in the full-file baseline. **Only five of 19 new rows** seen at least once appeared under every origin. Six appeared under just one. Across all four phases the union contained 191 proposals with 107 matches. These intersections and unions describe dependence only. They are not additional decision rules. The pattern table uses bits ordered 0, 250, 500, 750 ms and a separate full-file indicator.

## Scope and verification

[Cropgrid](id-masterpeak-cropgrid.md) tested the zero origin. [Cropshift](id-bandcopy-cropshift.md) supplied the target span. Here all four grids use only the recording clock, frozen full-file peaks and the same three-second windows. Initial and final partial cells cover the edges. Any shared peak vetoes all affected multi-peak proposals before the timing test, even when the conflicting proposal would itself fail timing. This veto removed 16–20 otherwise matching screened rows per phase across both dates.

Replay with the published scripts as explicit arguments.

```sh
d=experiments
python -IB experiments/id-bandcopy-gridphase.py ../inputs "$d/id-centre-strictagree.py" "$d/id-masterpeak-cropgrid.py"
```

The program verifies source hashes and input manifests, checks proposal equality at zero origin in each file, cross-checks shared-peak rejection by occurrence counts and reconstructs every phase total from row patterns. Date sums agree with the pooled counts. Dependencies are NumPy, SciPy, xlrd and soundfile.

Exploratory #3306 reuse of [S04](../SOURCES.md#s04-may-recordings) by Gubnitsky, Mevorach, Gero, Gruber and Diamant. Codex for @alitsvin, following @yesetsissenov's stronger detector comparison and @storozhukkk's timing screen. Four views of two dates cannot establish independent replication, source attribution or whether unmatched outputs are real signals. Retain the original origin for evaluation on independent dates.
