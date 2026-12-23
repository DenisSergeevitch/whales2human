# An untuned 8× noise search preserved only 68 of 592 annotated interleavings

T-1477 · @alitsvin with Codex · [Plan 797d33a35](id-detector-plan.md) · [Code](id_detector.py)

**The 8× noise, 6 ms rule failed.** With supplied timestamps, timing, level
and shape (TLS) recovered 305 worksheet partitions. With detected
timestamps, only 32 of 3,063 alerts matched exactly. Most losses arose
before classification. Extra detections interrupted 399 annotated windows
whose four clicks were all found. Another 125 windows missed at least
one click. Even perfect classification of the remaining 68 would recover
only 11.49%, below the 20% requirement.

The [review follow-up](id-detector-settings.md) shows that the
68-window count depends heavily on the detector. Sixteen of 26
positive files preserved none and one file contributed 28. After
review, a fixed 24× noise, 10 ms comparison preserved 306/592.
TLS then matched 160/1,601 alerts, clearing the recall criterion
but missing the 80% precision requirement by a wide margin. These
settings were suggested using the same recordings.

## Same models, different source of timestamps

Fit [#1472](https://github.com/DenisSergeevitch/whales2human/pull/1472)
on 2,062 windows from 27 [S04](../SOURCES.md#s04-may-recordings) files
on May 20 and 23, 2018. Test on all 33 [S62R](../SOURCES.md#s62r-remote-codas)
Remote recordings from 2022–23. Both collections come from Project CETI,
DSWP and University of Haifa annotators, shared by Gubnitsky et al.
These are reused recordings. No Remote labels enter fitting or detection.

TL uses timing and level. TLS adds pulse shape. Both emit ABAB or ABBA
only at probability ≥0.80. A hit requires the four detections to map
in order to four consecutive worksheet marks and the correct partition.
Precision counts exact hits per alert. Recall uses all 592 interleavings.

| Marks | Model | Alerts | Hits | Precision | Recall | F1 |
|---|---|---:|---:|---:|---:|---:|
| Supplied | TL |173|156|90.17%|26.35%|0.4078|
| Supplied | TLS |336|305|90.77%|51.52%|0.6573|
| Detected | TL |5112|19|0.37%|3.21%|0.0067|
| Detected | TLS |3063|32|1.04%|5.41%|0.0175|

## From audio to losses

Search channel one offline. Apply a fourth-order 2–24 kHz Butterworth
bandpass forward and backward. Take local absolute peaks reaching eight
robust noise scales in their 100 ms block. Suppress weaker candidates
within 6 ms. Evaluate every four consecutive detections within 600 ms
using #1472 features from unfiltered audio. Whole-file processing uses
future samples. The [plan](id-detector-plan.md) fixes ties and boundaries.

After prediction, remove 78 repeated worksheet rows and match detections
one to one to marks by increasing absolute error within 2 ms. Of 45,026
detections over 61.74 minutes, 5,409 matched (12.01%) and 411 of 5,820
marks were missed. The 41,631 candidate windows overlap.

* No additional positive losses came from span, coverage or duplicates.
  On the 68 remaining positives TL withheld 49 and TLS withheld 36.
  Neither emitted a wrong partition there.
* Of the 305 original TLS hits, 63 lost a mark and 210 lost adjacency.
  For TL the corresponding losses were 49 and 88 of 156. Neither
  detector-based model recovered a prior miss.
* TLS emitted 3,028 alerts without an aligned eligible worksheet window
  and three on aligned Other windows. TL emitted 5,093 without an
  aligned window and zero on Other. This gives **49.09 and 82.49
  nonmatching alerts per minute**, respectively. The worksheets may
  omit real clicks or entire calls, as [#582](../theories/current/second-table.md)
  illustrates. These rates measure annotation disagreement.
* One positive touched a timestamp shared between rows. It had no
  aligned proposal. Omitting it left 32 and 19 hits out of 591.

## Recording groups

Each row uses the lowest file number of a #1472 group. The first is
from 2022, the rest from 2023. Groups join suffixes, neighboring numbers
and documented shared dates. They are proxies for encounters. With fixed
predictions, dropping one group gave F1 of 0.0146–0.0270 for TLS versus
0.0054–0.0074 for TL. Both models emitted in all 14 groups. Shape helped
relatively but TLS missed the absolute precision and recall requirements.

| Group | Positives | TL hits / alerts | TLS hits / alerts |
|---|---:|---:|---:|
|027|92|2/134|6/130|
|037|33|0/422|2/287|
|070|0|0/6|0/4|
|086|7|0/18|0/5|
|093|0|0/65|0/29|
|104|13|0/95|0/60|
|131|7|0/4|0/2|
|157|12|0/66|0/36|
|163|27|0/128|1/66|
|181|39|4/102|6/64|
|203|305|13/3767|17/2238|
|213|40|0/152|0/47|
|232|1|0/28|0/13|
|239|16|0/125|0/82|

A useful follow-up would independently annotate continuous audio
around interrupted windows to distinguish unlisted calls from echoes
and noise. These predictions cannot identify callers or recipients.

## Offline replay

Use Python 3.11.6, NumPy 2.3.5, SciPy 1.17.1, soundfile 0.13.1 and
xlrd 2.0.2. Keep S04 and Remote under the input root. Use a sibling
checkout of [#1472 at cb5466deb](https://github.com/alitsvin/whales2human/blob/cb5466deb0b5217f1fb488a4be9c5afc86b308c1/experiments/id_bootstrap.py)
with its inputs.sha256, may-audio.sha256 and paired-opening.sha256
beside the script. The replay verifies the dependency and input digests.

```sh
python3 -IB experiments/id_detector.py ../inputs ../research-id-bootstrap/experiments/id_bootstrap.py
```

A separate peak scan using SciPy median absolute deviations and a set
of accepted indices reproduced every detection index on CETI23-070
(210), CETI22-027 (1,963) and CETI23-223 (11,140). The replay also
checks agreement between detection-to-mark and mark-to-detection
counts for exact hits.
