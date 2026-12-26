# Two early pairs qualify for a cross-recorder continuity check

**Stopped at support.** On 2 and 4 November 2019, one minute each had two linked early groups separated by at least 15° on BLE2018-384 and less than 15° on BLE2019-705. This gives two recording pairs and two UTC dates. The [plan](id-bandnull-approach-plan.md) required three of each. We did not score the next 30 seconds, rotated clocks or exchanged partners. No result on track continuity follows.

| Early condition | Minutes |
|---|---:|
| One complete A minute inside a single B recording |573|
| At least two early A groups |370|
| Chosen A pair separated by ≥15° |310|
| At least two early B groups |302|
| At least one of the selected A groups uniquely linked both ways |127|
| Both linked |31|
| Both linked in a common ten-second bin |31|
| Those B groups separated by <15° |2|

Among the 302 windows, 275 have *some* close pair on B. That need not be the pair heard on A. The 31 linked minutes span six dates. Coarse clock alignment, echoes, crowded groups and the choice of a single A pair limit support. Small angular separation does not establish a path crossing.

## Why this differs

[#3063](https://github.com/DenisSergeevitch/whales2human/pull/3063) tested persistence with separation on both devices, whole-recording track assignments and minute-wide selection. [#2326](https://github.com/DenisSergeevitch/whales2human/pull/2326) compared peak order between pairs of hydrophones on one instrument. Here the SQL query reads only early detections for grouping, without track, species, echo or fit fields. The 573 windows include files outside the original quality screen. Angles use full local direction vectors. Only a single selected pair on A may qualify. All early groups on both sides compete for timing links. Filtering does not use the subsequent half-minute, though upstream detection, clock correction and array calibration are inherited. Adjacent A minutes can share recordings. Neither a direction nor a timing link establishes identity.

## Reproduction

[Code](id_bandnull_approach.py) · [UTC counts](id-bandnull-approach.csv). Python 3.11, NumPy 2.3.5, DuckDB 1.2.2. An independent integer lag sweep and greedy match reproduced the early links and all daily counts.

Place four tables directly in a temporary directory. From [@lemonleks's #2986 release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes) use BLE2018-384.parquet and BLE2019-705.parquet. From [the pinned recording tables](https://github.com/lemonleks/whales2human/tree/b9f9718b88d8be8edcbbe61481cea6ef6e3f5d1d/experiments/whale-minutes/recordings) use BLE2018-384.csv.gz and BLE2019-705.csv.gz. Total 122,202,255 bytes. All four SHA-256 values match the [published manifest](https://github.com/eugeneasib/whales2human/blob/e191ee2815bd12bc4b8f15a85b227ce0a2b67201/experiments/two-track-minutes/plan.md#immutable-inputs-sha-256). Run `python3 -IB experiments/id_bandnull_approach.py /path/to/temporary-directory`. No raw audio, click rows or downloaded tables included.

Credit to UNH, JASCO Applied Sciences, the ADEON team and [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90), @abarsegov for directional grouping, @lemonleks for the derived release, @alitsvin for the #1600 clock alignment and @eugeneasib for the #3063 matching rules.

[Reversing the recorders](id-bandnull-reverse.md) on the same physical windows yielded one qualifying minute on November 5. We kept both orientations separate.
