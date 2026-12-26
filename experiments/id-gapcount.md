# The largest height gap often recovered worksheet counts but overcounted Remote

[Plan 48cb9d25b](id-gapcount-plan.md) · [Code](id_gapcount.py) · [Coverage](id-gapcount-coverage.csv) · [Seconds](id-gapcount-decisions.csv) · [Groups and omissions](id-gapcount-summary.csv)

**The planned two-panel test failed.** On Remote, the largest height
gap recovered the worksheet count in 44.2% of eligible seconds but
averaged 1.968 marks of absolute error, worse than always predicting
three (1.803). It overcounted 687 seconds and undercounted 155.
On S04 it recovered 69.5% and improved both metrics on both dates.
There were 226 overcounts and 124 undercounts.

| Test and rule | Exact count | All times within 2 ms | Count alone | Mean absolute error |
|---|---:|---:|---:|---:|
| Remote gap |668/1510|603|65|1.968|
| Remote mode |287/1510|219|68|2.725|
| Remote median |240/1510|168|72|1.803|
| S04 gap |797/1147|713|84|0.818|
| S04 mode |240/1147|222|18|2.524|
| S04 median |219/1147|187|32|1.704|

Both opposite-panel modes were one and both medians three.
For every rule, compare the selected count of strongest surviving
peaks and the supplied times in chronological order. Exact count
can include replacement of a missed target by an unrelated peak.

## Coverage before evaluation

| Panel | Files | Full seconds | Empty | 1–12 entries | >12 entries | Entries in partial tails |
|---|---:|---:|---:|---:|---:|---:|
| Remote |33|3702|2179|1510|13|0|
| S04 |27|3712|2549|1147|16|3|

Only seconds with one to twelve entries are evaluated. This privilege
prevents an interpretation as detection on continuous audio. The
excluded dense seconds had 195 Remote and 376 S04 entries. Deduplicate
identical whole timing rows per file and keep shared timestamps
on distinct rows. No tested second lacked 13 survivors.

For internal gaps at or below 10 ms, Remote recovered the count
in 4/34 and all times in 1/34. S04 recovered 3/14 and 0/14.
Thirteen Remote seconds contained tied times. None had the correct
count. The minimum peak spacing limits recovery here. Clipped
seconds were retained, one Remote and 427 S04. On S04 249/427
clipped and 548/720 other seconds had the right count.

## Date sensitivity

Across 23 Remote date-group omissions the gap always improved exact
count over both constants. Its absolute error remained 0.048 to 0.315
higher than the median. Date groups include filename proxies.
Only nine individual groups beat the median on absolute error.
S04 May 20 had 576/860 exact with MAE 0.935 versus 1.800 for the
median. May 23 had 221/287 exact with MAE 0.467 versus 1.418.
Recordings and adjacent intervals share conditions. This checks
annotation recovery on reused data and cannot establish the number
of real clicks or animals.

## Replay

Take one-second bins from file start. Separately filter each with
20 ms context. Apply the original 3–20 kHz absolute height search
with >10 ms suppression. Choose k from 1 through 12 at the largest
log ratio of consecutive heights, earlier ties. The grid removes
the supplied count and coarse target bounds of
[#2260](https://github.com/DenisSergeevitch/whales2human/pull/2260).
No outcome tuning. Recomputing ratios without logs and matching
times by proximity reproduced every gap decision. Repeated maximum
selection independently reproduced all 13 peaks on the first
eligible second of every file.

Use Project CETI, DSWP and University of Haifa [Remote](../SOURCES.md#s62r-remote-codas) and
Gubnitsky et al. [S04](../SOURCES.md#s04-may-recordings) files in the repository
manifests, Python 3.11+, NumPy 2.3.5, SoundFile 0.13.1, SciPy 1.17.1
and xlrd 2.0.2. The script verifies worksheet hashes and audio format.
It reads only eligible seconds with context and does not hash entire
audio files. The script reconstructs worksheet offsets in memory.
Only detector peak positions are stored relative to the second.
The cleaned decisions table has SHA-256
`abbb160399c14906fe60c82d6bcd2fc6fc23a709527e87fde03051799bd38f57`.
All 2,657 rows matched the earlier output byte for byte after
excluding worksheet offsets. Coverage and summaries were unchanged.

For each second, shifting all its worksheet marks together by one
sample in at least one direction kept them inside the second and
preserved every flag and score. Thus the table alone does not specify
the exact annotation offsets. Successful matches still indicate
proximity to the detector peaks within the stated tolerance.

```sh
python3 -IB experiments/id_gapcount.py ../inputs
git diff --exit-code -- experiments/id-gapcount-*.csv
```
