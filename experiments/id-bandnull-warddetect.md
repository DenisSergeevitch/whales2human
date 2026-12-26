# Extra detections prevent most exact row matches

On full Remote test recordings the fixed detector found a counterpart for **4,089 of 4,400 pooled marks**. All marks had counterparts on 767 of 925 worksheet rows. Yet the spectral rule recovered only **5 of 925 rows**, compared with [614 given annotation times](id-bandnull-remotesplit.md). Level recovered 51. Even its output precision against listed rows was just 45/687 (6.55%).

[Plan](id-bandnull-warddetect-plan.md) · [Code](id-bandnull-warddetect.py) · [Counts by group and omission](id-bandnull-warddetect.csv)

| Rule on identical detections | Exact rows | Missing a detection | Together with extras | Fragmented | Exact multi-mark outputs / issued |
|---|---:|---:|---:|---:|---:|
| Gap |2|158|765|0|2/414|
| Gap + spectrum |5|158|762|0|5/433|
| Gap + level |51|158|704|12|45/687|

The four row columns partition the 925 listed rows. Rows missing a detection are counted first. Among complete rows, fragmented means the matched peaks span different outputs. Repeated worksheet entries count separately for recall. There are 847 distinct pooled sets. Precision credits a proposal once and excludes 87 singleton outputs per method. Of 36,120 peaks, 32,031 have no pooled counterpart within the matching rule. Unlisted peaks may include real clicks. The 0.55 s rule can join thousands of peaks into one group (maximum 7,310) and one binary split cannot reconstruct many rows from it.

## Dates and dependence

| Excluded groups | Rows left | Gap | Spectrum | Level |
|---|---:|---:|---:|---:|
| Both containing March 13 |217|0|1|17|
| Documented shared days (March 4 and 10) |897|2|5|50|
| Also inferred shared March 13 |189|0|1|16|
| Also possible overlap with 093 (086 and 104) |174|0|1|13|

One group containing 203 and 205 accounts for both gap matches, four spectral matches and 22 level matches. The numbered groups are not independent encounters. Date assumptions follow [#3292](https://github.com/DenisSergeevitch/whales2human/pull/3292). Dates remain incomplete. The file-only exclusion in the CSV retains 203 and its variants.

## Procedure

[#1477](id-detector.md) and [the window study](id-window-plan.md) tested four-mark interleavings. [Clutter filtering](id-clutter-plan.md) added learned selection. Here all 18 complete files go through #1477's unmodified detector rule with no filtering by worksheet coverage. Channel one at 96 kHz, whole-file zero-phase fourth-order Butterworth bandpass 2–24 kHz. In successive 100 ms blocks, keep absolute peaks at eight robust noise scales or higher. Suppress within 6 ms of stronger peaks. Future samples enter this offline procedure.

Break above 52,800 samples. Apply the same Ward cut and silhouette rule using either [unit spectra](id-bandnull-remotesplit-plan.md) or [log RMS](id-centre-wardlevel-plan.md). Cut only groups of at least eight, both children at least three, mean silhouette at least 0.50. With supplied marks the gap check reproduces 444/925.

For scoring, pool worksheet marks within less than 0.5 ms of the last retained time, then round to samples. Assign one-to-one within ±192 samples by smallest error, then detection and pooled order. A proposal must equal the entire matched set with no extras. Detection neighborhoods are disjoint, allowing a second nearest-mark check. Independently comparing sorted equal-length proposals to each original unpooled row within ±192 samples gives the same aggregate exact counts and precision numerators. Neither score verifies a caller.

Run with Python 3.11, NumPy, SciPy, xlrd and soundfile on [S62R](../SOURCES.md#s62r-remote-codas) from Project CETI and DSWP with University of Haifa annotations by Gubnitsky, Diamant and colleagues. Input hashes use Git object 134c8a46e.

```sh
python3 -IB experiments/id-bandnull-warddetect.py ../inputs/Remote
git diff --exit-code -- experiments/id-bandnull-warddetect.csv
```
