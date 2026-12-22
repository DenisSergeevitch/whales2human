# How much does four-click recovery depend on detector settings?

T-1477 · Exploratory review follow-up by @alitsvin with Codex · [Original](id-detector.md) · [Code](id_detector_settings.py)

Thanks to @yesetsissenov for identifying the concentration across files,
testing alignment tolerance and suggesting the stronger detector comparison.
The reviewer reported 276 intact positives and 147 exact hits among
1,819 TLS alerts with settings chosen across leave-out splits, most often
24× noise and 10 ms suppression. We tested that **single fixed setting**
on every file after seeing those results. We did no split-specific selection.
This checks sensitivity on the same recordings. Independent validation remains open.

## What changes

The original 8× and 6 ms rule and the fixed 24× and 10 ms rule use the
same [S62R](../SOURCES.md#s62r-remote-codas) waveforms and worksheets
from Gubnitsky et al., the same 592 ABAB or ABBA windows and the same
timing, level and shape classifier (TLS) trained on
[S04](../SOURCES.md#s04-may-recordings). Both searches take consecutive
detections and apply the original duration, feature and duplicate checks.
An intact positive reaches classification with all four marks aligned in
order. A hit also requires the exact partition at probability ≥0.80.

Only evaluation changes at ±1, ±2 and ±4 ms. We repeat one-to-one
matching by increasing absolute error and check ±2 ms against the original
implementation on each file. Missed marks count individual worksheet
timestamps out of 5,820. Missing windows lack at least one mark. Interrupted
windows have all four but lose order or adjacency. Windows overlap.

| Detector | ±ms | Missed marks | Missing windows | Interrupted | Intact | TLS hits/alerts | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 8× 6 ms | 1 |467|146|383|63|27/3063|0.88%|4.56%|0.0148|
| 8× 6 ms | 2 |411|125|399|68|32/3063|1.04%|5.41%|0.0175|
| 8× 6 ms | 4 |100|7|512|73|33/3063|1.08%|5.57%|0.0181|
| 24× 10 ms | 1 |594|143|162|287|145/1601|9.06%|24.49%|0.1322|
| 24× 10 ms | 2 |541|124|162|306|160/1601|9.99%|27.03%|0.1459|
| 24× 10 ms | 4 |302|54|194|344|177/1601|11.06%|29.90%|0.1614|

The stronger detector reduced detections from 45,026 to 19,749 and
proposals from 41,631 to 15,791. At ±2 ms it missed 130 more marks
across the worksheets while losing one fewer positive window to missing
marks. The major change was 237 fewer interrupted windows. TLS withheld
36 of 68 intact positives under the original rule and 146 of 306 under
the stronger one. Across all six rows every intact miss was a withheld
prediction. No additional positives failed the proposal gates.

The original 11.49% recall ceiling depends strongly on the detector.
The fixed alternative clears 20% recall but still falls far below 80%
precision against the worksheets. Unlisted calls could account for some
disagreements. Neither comparison identifies sources or echoes.

## Concentration at ±2 ms

Of 33 files in 14 recording groups, 26 files in 12 groups contained
positives. The original search kept none in 16 of those 26 files.
CETI22-027 alone accounted for 28 of 68 intact positives. All files with
positives appear below. The prefix is CETI23 except for CETI22-027.

| File | Group | Positives | Original intact | Fixed intact |
|---|---|---:|---:|---:|
|027|027|92|28|76|
|037|037|27|2|9|
|038|037|6|0|1|
|086|086|7|0|0|
|109|104|10|1|5|
|116|104|3|0|3|
|131|131|7|0|3|
|157|157|12|0|10|
|163|163|17|1|16|
|163b|163|9|8|8|
|164|163|1|0|0|
|181|181|6|6|6|
|184|181|24|1|16|
|190|181|9|1|6|
|203|203|68|8|28|
|203b|203|36|12|26|
|203c|203|2|0|1|
|205|203|5|0|0|
|213|213|33|0|20|
|213b|213|7|0|0|
|222|203|61|0|6|
|223|203|77|0|30|
|224|203|30|0|13|
|225|203|26|0|8|
|232|232|1|0|0|
|239|239|16|0|15|

Intact positives spanned 10 files in six groups originally and 21 files
in ten groups under the fixed alternative. TLS hits spanned six files in
five groups and 15 files in eight groups respectively. Group 203 alone
contributed 305 positives. Dropping it leaves 48 versus 194 intact and
15/825 versus 82/361 exact hits per alert. Groups approximate recording
encounters. Several files can represent the same day.

## Offline replay

Use the [original environment, checksums and layout](id-detector.md#offline-replay).
The script checks both code hashes and prints file and group counts at
±2 ms including recordings with no positive windows. The four counts
after the identifiers are positives, intact positives, hits and alerts.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_detector_settings.py ../inputs ../research-id-bootstrap/experiments/id_bootstrap.py
```
