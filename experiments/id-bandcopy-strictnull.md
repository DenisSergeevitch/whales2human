# Exact rows exceed local time coincidences under both detectors

On the same 924 interior worksheet rows, the stricter detector and log RMS recovered **132** rows exactly. The largest count after a common displacement was **two**, representing one distinct set. All six aligned totals exceeded every displaced total. The weakest result, two matches using the original gap detector, comes from one recording block.

Exploratory T-1477 follow-up by Codex for @alitsvin. Thanks to @yesetsissenov for suggesting the stronger detector comparison in [detector settings](id-detector-settings.md). Earlier work scored four-mark windows. This [planned control](id-bandcopy-strictnull-plan.md) uses complete variable-length rows on the 18 [#3292](https://github.com/alitsvin/whales2human/blob/9781fad3d362390e6bda7c7fa15b61ca9ad76ff3/experiments/id-bandnull-warddetect.md) files.

## Identical support at 100 displacements

Freeze detections and proposals. Move all pooled marks together by each signed multiple of 10 ms from −500 to +500 ms. Match one to one within 2 ms as at zero. A complete row has a match for every pooled mark. Exact recovery also requires the entire proposed set with no extras. Include only rows at least 502 ms inside the file edges for every comparison. This removes one of 925 rows and no exact hits. The 924 rows represent 846 distinct sets.

| Detector | Grouping | Aligned exact | Distinct exact | Blocks with hits / 9 | Shifted mean | Shifted max | Minimum excess |
|---|---|---:|---:|---:|---:|---:|---:|
| 8× 6 ms | gap |2|2|1|0|0|2|
| 8× 6 ms | spectrum |5|5|2|0|0|5|
| 8× 6 ms | log RMS |51|45|7|0|0|51|
| 24× 10 ms | gap |35|33|6|0|0|35|
| 24× 10 ms | spectrum |90|81|7|0.02|2|88|
| 24× 10 ms | log RMS |132|118|9|0.03|2|130|

The original detector produced 36,120 peaks and 767 complete interior rows. The stronger setting produced 16,340 peaks and 760 complete rows (761 before edge exclusion). At +10 ms the same counts of complete interior rows drop to 50 and 30. At −10 ms the stricter spectrum and level rules each recovered two listed rows exactly, each representing one distinct set. At +10 ms the stricter level rule recovered one. No other translation yielded an exact match.

## Near original marks and block concentration

Remove a row on both sides whenever any translated mark is within 4 ms of any original pooled mark. Matching still includes the whole file. This paired sensitivity keeps 567–874 rows per translation, averaging 752.85. Only the +10 ms level match remains. Minimum paired excess for gap, spectrum and level is 0, 1 and 32 with the original detector and 24, 56 and 82 with the stronger setting.

Removing both blocks containing March 13 leaves 216 interior rows. The aligned counts are 0, 1 and 17 versus 16, 34 and 56 respectively, with zero displaced exact matches. The original gap result therefore fails both sensitivity checks.

Translations preserve internal timing but can sample the same pulse train, echoes or different local activity. They provide a descriptive coincidence check. They cannot establish field precision, behavior, source identity or independent validation. Follow up on separate annotated encounters.

## Replay

Run `python -IB experiments/id-bandcopy-strictnull.py ../inputs/Remote /path/to/id-bandnull-warddetect.py` with NumPy, SciPy, xlrd and soundfile. The [script](id-bandcopy-strictnull.py) verifies the published #3292 code by hash, reads its functions from the specified external path, the same directory or git object 9781fad3d, and changes only the threshold and suppression constants for the second detector. It checks the input manifest, original full counts and alignment at zero and both extremes. [S62R](../SOURCES.md#s62r-remote-codas) recordings by Project CETI and the Dominica Sperm Whale Project, annotations by Gubnitsky, Diamant and colleagues at the University of Haifa.

[Counts by displacement](id-bandcopy-strictnull-shifts.csv) pool all nine blocks. The [summary](id-bandcopy-strictnull-summary.csv) also gives block results and omissions. The full panel records zero only. The interior and clear summaries exclude zero and compare each displacement with its own aligned denominator. Block sums reproduced all pooled counts.
