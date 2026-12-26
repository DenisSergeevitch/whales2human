# Knowing the target interval improves grouping on unchanged S04 detections

Restricting grouping to the listed row plus 0.5 s on either side increased exact recovery from **137 to 211 of 754 rows**. After the timing screen, recovery increased from **88 to 131**. Every changed decision occurred where the interval cut through an existing gap group. The waveform, detected peaks and feature windows were identical wherever the two runs used the same peak.

[Plan](id-bandnull-cropgroup-plan.md) · [Code](id-bandnull-cropgroup.py) · [Dates, boundary cuts and paired counts](id-bandnull-cropgroup.csv)

## Paired decisions

| Date | Eligible rows | Before screen, full → restricted | Gained / lost | After screen, full → restricted | Gained / lost |
|---|---:|---:|---:|---:|---:|
| May 20, 2018 |584|83 → 137|54 / 0|58 → 90|32 / 0|
| May 23, 2018 |170|54 → 74|22 / 2|30 → 41|12 / 1|
| Both |754|137 → 211|76 / 2|88 → 131|44 / 1|

Two rows on each date lacked a full margin. None was an original hit. All marks had counterparts for 615 of the remaining 754 rows. The other 139 could not be repaired by regrouping. Among the 615 fully detected targets, 455 had their own gap group shortened. Exact recovery on those 455 went from 37 to 111 before screening and 22 to 65 afterwards.

| Boundary cutting a full group | Rows | Before, gained / lost | After, gained / lost |
|---|---:|---:|---:|
| Neither |185|0 / 0|0 / 0|
| Left only |150|23 / 2|15 / 1|
| Right only |117|16 / 0|13 / 0|
| Both |302|37 / 0|16 / 0|

A cut separates neighboring detections at most 0.55 s apart. On intact groups the program verifies that proposals inside the interval are unchanged. The CSV also identifies the side cutting the target's own group for fully detected rows. Direct sorted matching to original worksheet times within ±2 ms agreed on every paired decision with the full-file one-to-one assignment.

## What this isolates

The [upper bound](id-bandcopy-strictbound.md) allowed ideal peak removal and the [second pause test](id-centre-strictregap.md) used only detected gaps. Here each target supplies its own boundaries after the [strict full-file processing](id-centre-strictagree.md). Retain peaks in the closed interval, then repeat the 0.55 s grouping and one RMS Ward split using the original filtered waveform including samples beyond the interval. Use inclusive S04 results without a clipping veto. The [timing screen](id-bandnull-strictgate.md) keeps 4–7 peaks with gaps of 60–450 ms and duration at most 2 s. The full-file replay checked 137/1,224 exact proposals and 88/167 screened proposals before margin exclusions.

This is an oracle diagnostic. Nearby targets can reuse peaks or imply incompatible partitions. Restricted hits cannot be interpreted as simultaneous recovery or precision of a blind detector. The result identifies a grouping effect distinct from [resampling at crop edges](id-centre-strictedge.md). It does not validate callers or explain a difference between recording systems.

## Replay

Python 3.11 with NumPy, SciPy, soundfile and xlrd. Use the 27 [S04](../SOURCES.md#s04-may-recordings) pairs from Gubnitsky, Mevorach, Gero, Gruber and Diamant under S04. Supply the [pinned evaluator](https://github.com/alitsvin/whales2human/blob/df756b02454c8374e69d5b9a6292fbcef3889285/experiments/id-centre-strictagree.py) and Git object 134c8a46e for its manifests.

```sh
python3 -IB experiments/id-bandnull-cropgroup.py ../inputs experiments/id-centre-strictagree.py
git diff --exit-code -- experiments/id-bandnull-cropgroup.csv
```
