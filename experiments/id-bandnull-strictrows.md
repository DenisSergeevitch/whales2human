# A higher detection threshold recovers more complete rows

The fixed 24× noise and 10 ms detector cut the number of peaks from 36,120 to 16,340 on the same 18 Remote recordings. With spectral splitting, exact recovery rose from **5 to 90 of 925 listed rows**. With level splitting it rose from **51 to 132**. Most of the gain already appeared at 24× with the original 6 ms suppression. Even the stronger detector left hundreds of otherwise complete rows joined to extra peaks.

[Plan](id-bandnull-strictrows-plan.md) · [Code](id-bandnull-strictrows.py) · [Counts, precision, group means and omissions](id-bandnull-strictrows.csv)

## Fixed comparison

Credit to @yesetsissenov for the stronger detector comparison in the [#1477 review](id-detector-settings.md). That work considered selected four-mark interleavings. Here the [#3292 whole-row evaluation](https://github.com/alitsvin/whales2human/blob/9781fad3d362390e6bda7c7fa15b61ca9ad76ff3/experiments/id-bandnull-warddetect.md) receives every retained first-channel peak. Both settings were previously examined on this archive. We crossed the two choices without fitting either parameter or choosing a winner per file.

| Noise / suppression | Peaks | Matched / 4,400 | Fully covered / 925 | Gap exact | Spectrum exact | Level exact |
|---|---:|---:|---:|---:|---:|---:|
| 8× / 6 ms |36,120|4,089|767|2|5|51|
| 24× / 10 ms |16,340|4,075|761|35|90|132|
| 24× / 6 ms |18,758|4,049|753|29|77|128|
| 8× / 10 ms |29,328|4,120|776|3|7|53|

A covered row has a detection for every pooled timestamp. Exact credit also requires a single proposal with no other detections. At 24×/10 ms, 164 rows miss at least one mark. Of the 761 covered rows, spectrum leaves 667 together with extras and fragments four. Level leaves 577 together with extras and fragments 52. The longest gap group still spans 2,614 peaks. Extra peaks need not be spurious sounds.

| Noise / suppression | Gap precision | Spectrum precision | Level precision |
|---|---:|---:|---:|
| 8× / 6 ms |2/414|5/433|45/687|
| 24× / 10 ms |33/575|81/657|118/866|
| 24× / 6 ms |29/633|68/714|112/946|
| 8× / 10 ms |3/400|7/417|48/657|

Precision counts each multi-mark proposal once. Repeated worksheet rows can give multiple recall credits. All four settings use the same ±2 ms one-to-one matching of detections to pooled marks and the same three grouping rules. Direct sorted matching to each original unpooled row reproduced all aggregate exact counts and precision numerators.

## Concentration

With equal weights for nine numbered groups, average recall at 8×/6 ms versus 24×/10 ms was 0.13% → 6.95% for gap, 0.35% → 16.57% for spectrum and 9.49% → 25.03% for level. Mean precision went from 0.16% to 7.49%, 0.44% to 14.79% and 5.89% to 18.76% respectively. All nine groups had multi-mark proposals. Each single group omission leaves gains of at least 23, 58 and 57 exact rows respectively. Group sizes vary from seven to 535 rows.

| Groups excluded | Rows left | Gap 8×/6 → 24×/10 | Spectrum | Level |
|---|---:|---:|---:|---:|
| Both containing March 13 |217|0 → 16|1 → 34|17 → 56|
| Documented shared days (March 4 and 10) |897|2 → 35|5 → 88|50 → 124|
| Also inferred shared March 13 |189|0 → 16|1 → 32|16 → 48|
| Also possible overlap with 093 (086 and 104) |174|0 → 14|1 → 29|13 → 44|

The exclusions concern the [#3276](https://github.com/DenisSergeevitch/whales2human/pull/3276) development split. Missing dates and prior detector work prevent independent validation. The results describe worksheet agreement, without identifying emitters.

## Replay

Supply [S62R](../SOURCES.md#s62r-remote-codas) from Project CETI and DSWP, annotations from Gubnitsky, Diamant and colleagues. Python 3.11 with NumPy, SciPy, xlrd and soundfile. Run from the repository with Git object 134c8a46e for the input manifest. Pass the [published evaluator](https://github.com/alitsvin/whales2human/blob/9781fad3d362390e6bda7c7fa15b61ca9ad76ff3/experiments/id-bandnull-warddetect.py) as a local path, or omit the second argument if the cited Git commit is available. The driver checks its SHA-256, runs it in scratch, checks the published CSV digest and verifies every original detection before calling its grouping and evaluation functions.

```sh
python3 -IB experiments/id-bandnull-strictrows.py ../inputs/Remote /path/to/id-bandnull-warddetect.py
git diff --exit-code -- experiments/id-bandnull-strictrows.csv
```
