# A fixed timing screen raises precision but discards complete rows

On Remote the screen kept **106 of 118 correct proposals** while reducing the review list from 866 to 226. On S04 it kept **88 of 137** while cutting the list from 1,224 to 167. The improvement in precision costs more correct calls on S04. Requiring four to seven peaks alone kept all 118 Remote hits, but that result did not transfer to S04.

[Plan](id-bandnull-strictgate-plan.md) · [Code](id-bandnull-strictgate.py) · [All combinations, groups, omissions and dates](id-bandnull-strictgate.csv)

## Price of each restriction

Cells count exact matches / multi-peak proposals issued. The S04 veto suppresses a Ward split when a cut touches near-full-scale input, retaining the unsplit parent.

| Screen | Remote | S04 | S04 veto |
|---|---:|---:|---:|
| Original RMS |118/866|137/1,224|79/1,030|
| Count only |118/368|124/395|77/321|
| Intervals only |106/269|90/247|52/191|
| Duration only |118/680|137/881|79/737|
| Count and duration |118/356|124/374|77/304|
| Intervals and duration |106/265|90/234|52/183|
| Count and intervals |106/226|88/167|52/121|
| All three, primary |106/226|88/167|52/121|

After count screening, the interval requirement removed 142 proposals including 12 hits on Remote and 228 including 36 hits on S04. Duration removed no further proposals after count and interval screening. At the primary screen's observed volume, random retention within each numbered group or date would preserve 37.67 Remote, 18.50 S04 and 9.92 S04 veto hits in expectation. Each group contributes its original precision times its retained proposal count.

| Panel | Precision before → after | Output retained | Correct proposals lost | Listed rows before → after |
|---|---:|---:|---:|---:|
| Remote |13.6% → 46.9%|26.1%|12|132 → 119 of 925|
| S04 |11.2% → 52.7%|13.6%|49|137 → 88 of 758|
| S04 veto |7.7% → 43.0%|11.7%|27|79 → 52 of 758|

Equal weight per Remote group gives 18.8% → 54.2% precision. Group 104 falls from 2/10 to 0/1. Removing both groups containing March 13 gives 52/252 → 41/72. Removing all plausible shared days gives 40/192 → 32/58. Dates remain incomplete. On May 20 S04 goes from 83/849 to 58/120 and on May 23 from 54/375 to 30/47. With the clipping veto these become 65/748 to 45/105 and 14/282 to 7/16.

## What was transferred

[#579's plan](quiet-plan.md) by @storozhukkk sought unlisted overlapping trains. Transfer only its timing constraints to the [#3306 RMS outputs](https://github.com/alitsvin/whales2human/blob/df756b02454c8374e69d5b9a6292fbcef3889285/experiments/id-centre-strictagree.md). Each proposal must contain 4–7 detected peaks with successive gaps of 60–450 ms inclusive and total duration at most 2 s. The [#1477 stronger detector](id-detector-settings.md), suggested by @yesetsissenov, uses 24× local noise and 10 ms suppression. The single Ward split, timing and one-to-one ±2 ms evaluation remain unchanged. Selection uses no row labels, new search or fallback. Repeated worksheet entries can contribute multiple row credits per exact proposal. Unlisted proposals can be real signals. No independent biological labels, new encounter or online detection claim.

## Replay

From repository root use Python 3.11, NumPy, SciPy, xlrd and soundfile. Place [S62R](../SOURCES.md#s62r-remote-codas) in Remote and [S04](../SOURCES.md#s04-may-recordings) in S04 under the input directory. Credit Project CETI, DSWP, Gubnitsky, Diamant and colleagues. The driver checks the published parent Python and CSV digests and verifies original counts in every group before comparing filters. Pass the parent script path with its sibling CSV or omit the path if Git object df756b024 is available. The parent uses manifests at 134c8a46e.

```sh
python3 -IB experiments/id-bandnull-strictgate.py ../inputs experiments/id-centre-strictagree.py
git diff --exit-code -- experiments/id-bandnull-strictgate.csv
```
