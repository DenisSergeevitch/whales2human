# The first panel retains three informative encounters after both exclusions

[The #3162 audit](https://github.com/lemonleks/whales2human/blob/e44a9c5c2c945086a654a11769e7a5e05e843b3d/experiments/whale-minutes/studies.md) found the shift and compared 40 alternative removals. [#2239](https://github.com/DenisSergeevitch/whales2human/pull/2239) already identified the influential file. This check reproduces the shift from the original flags, separates reweighting, and asks how many circular alignments of the surviving sequences do just as well.

**Suggested qualification to #2239.** The first-panel excess falls from +0.48 to +0.19 percentage points after excluding the day flagged for likely other animals, or +0.21 after also excluding doubtful depth periods. Only five files from three encounters can contribute after both cuts. The sign criterion survives. The observed alignment ties many alternatives and cannot establish source counts. The vertical estimate remains +0.87 under the published exclusions.

## Where the change comes from

[April 6, 2019](https://github.com/lemonleks/whales2human/blob/e44a9c5c2c945086a654a11769e7a5e05e843b3d/experiments/whale-minutes/days.csv) is the only overlapping flagged station-day. All three AMAR384 files form one encounter. Two have constant train flags. In 20190406T224618Z the train flag is positive in eight of nine minutes and the depth flag in three, all coincident. The file gains 1/12 over other rotations with weight 1/27. The original +0.475456 pp loses 0.308642 pp directly and regains 0.020852 pp by reweighting eight remaining encounters. The day flag does not identify a species in this file.

The [orientation audit](https://github.com/lemonleks/whales2human/blob/e44a9c5c2c945086a654a11769e7a5e05e843b3d/experiments/whale-minutes/studies/verticals.csv) marks the first-minutes depth comparison from October 28 as wrong (median difference −60.5 m). The 66 excluded files across five days belong to a single zero-contribution encounter. The gain of 0.059432 pp under this cut alone is entirely reweighting. Removing data does not fix a bearing. The preceding October 3 period is classified unknown, even with median difference 12.95 m, and includes three of five remaining variable files. Dropping that period too is a stricter sensitivity only. Unknown cases remain in the published vertical comparison.

| Panel and omissions | Variable / all files | Variable encounters | Excess pp | Min after one encounter out | Matched position pp | Shared phase ≥ observed |
|---|---:|---:|---:|---:|---:|---:|
| First, none |6/152|4|0.4755|0.1877|1.6522|224/2187|
| First, day |5/149|3|0.1877|0.0954|1.9276|112/729|
| First, directions |6/86|4|0.5349|0.2145|1.9038|224/2187|
| First, both |5/83|3|0.2145|0.1113|2.2846|112/729|
| First, both plus unknown depth |2/39|2|0.1775|0.0463|1.1690|56/81|
| Vertical, all four masks |6/42|4|0.8656|0.4178|4.1421|581/6075|

## Conditional phase check

Keep the original flags, day and encounter membership and equal weights at each level after exclusions. For a fractional phase u, shift each train sequence of length n by floor(nu) positions and compare its agreement with the mean across the other n−1 shifts. Integrate exactly over uniform phase within encounter, independently across encounters. This preserves each sequence and couples shifts across files without asserting that recording starts are synchronized. Matched position uses the same minute from other files on the same station-day with equal length.

After both cuts all five variable files tie their best rotation at zero. **112 of 729** encounter phase combinations (15.36%) tie that result, versus 5488/59049 (9.29%) with independent file shifts. A separate direct enumeration of overlapping positives confirms the former count. Without the unknown depth period 56/81 (69.14%) tie it. These are exploratory alignment fractions. The phases need not be exchangeable. No significance or identity claim follows.

[Plan](id-bandnull-revision-plan.md) · [Code](id_bandnull_revision.py) · [Exact fractions and ceilings](id-bandnull-revision.csv) · [Removed dates](id-bandnull-revision-removed.csv). Use Python 3 and the included [#2239 minute flags](https://github.com/alitsvin/whales2human/blob/bd29e82926f2cbb8b63949a3ac908d37d9597590/experiments/id-trackoverlap-minutes.csv). Place the linked days.csv and verticals.csv together. Credits to @lemonleks for #3162, @yesetsissenov and @abarsegov for the original trackers, UNH and JASCO via NOAA ADEON for the recordings. No audio read.

```sh
python3 -IB experiments/id_bandnull_revision.py /path/to/derived-tables
git diff --exit-code -- experiments/id-bandnull-revision*.csv
```
