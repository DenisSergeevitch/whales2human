# Only ten annotated interleavings survived the March waveform search

T-1508 · @alitsvin with Codex · [Plan 1114fc2f9](id-transfer-plan.md) · [Code](id_transfer.py)

**Inconclusive.** Only 10 of 116 annotated interleavings reached
classification, below the required 20. At the same number of alerts
per segment, all three rules recovered nine. Adding event quality
gained one hit and lost one against #1480. Given the annotated times,
the original S04 classifier recovered 105. The search left too few
intact windows to establish a ranking advantage.

A [post hoc suppression check](id-transfer-suppression.md) changed
the search itself. Keeping earlier peaks within 10 ms gave 56/235
on March S07 and 135/428 on Remote. The directional comparison tied
on Remote when one group was omitted. We chose the interval after
examining both datasets. A separate recount confirmed the results.

## One day with overlapping views

Reuse DSWP audio from Paradise et al. [S07](../SOURCES.md#s07-wham-clips)
and Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment),
sw061b, 2 March 2015. The [#914 sequence join](stereo_caller_label.py)
uses stereo clips 1204–1422 except 1390, table lines 2–219 and the
inferred half-second leading margin. It uses annotation metadata and
was studied before. No March data entered model fitting or scaling.

The 218 clips total 410.46 seconds. All 71 overlapping clip pairs
agreed exactly in stereo PCM within one sample in the initial audit.
Extending the first clip of each connected segment required 70 joins
(49 zero shifts, 11 at −1 and ten at +1 sample). There were 81 single
clips, 64 two-clip segments and three triple segments. The resulting
310.26 seconds of unique audio comprise 148 separate search intervals.
Never bridge gaps. The clock comes from the annotations. PCM verifies
relative offsets only where recordings overlap.

All 116 positives occurred in the 67 joined segments. No crop length,
identity, role or overlap flag entered a classifier. Nonetheless the
archive selects around calls, and the per-segment alert budget inherits
the crop boundaries. Rates here describe selected excerpts. They cannot
be extrapolated to continuous recordings.

## Frozen models and search

Use the [#1486](https://github.com/DenisSergeevitch/whales2human/pull/1486)
workflow with all 33 [S62R](../SOURCES.md#s62r-remote-codas) Remote
files for training. The Remote recordings and 27 [S04](../SOURCES.md#s04-may-recordings)
launch files come from Project CETI, DSWP and University of Haifa
annotators, shared by Gubnitsky et al. Train the event filter on all
14 Remote groups for March. For second-stage training, hold out the
destination Remote group when filtering it. This reproduces 7,922
retained peaks and 4,084 windows (3,836 Other, 212 ABAB, 36 ABBA).
TLS uses timing, level and shape. TLSQ also uses the four event logits,
their minimum and mean. The baseline uses S04-trained TLS at 0.80.

Resample channel one to 96 kHz before offline detection. Search every
segment. Match to annotations only for evaluation, one to one within
2 ms. A hit requires the four corresponding marks to be consecutive
in the worksheet and partitioned correctly. The baseline supplies
the alert count for each segment. Rank all eligible windows by the
higher pairing probability. Ranking the baseline itself recreated its
exact choices. The pooled sensitivity uses the same total quota over
all segments.

| Source and rule | Hits / alerts | Precision | Recall | F1 | Nonmatches/min | Pairs recovered / 45 |
|---|---:|---:|---:|---:|---:|---:|
| Supplied times, S04 TLS |105/109|96.33%|90.52%|0.9333|0.77|45|
| Search, #1480 |9/321|2.80%|7.76%|0.0412|60.34|5|
| Search, TLS |9/321|2.80%|7.76%|0.0412|60.34|5|
| Search, TLSQ |9/321|2.80%|7.76%|0.0412|60.34|5|
| Pooled TLS |5/321|1.56%|4.31%|0.0229|61.11|4|
| Pooled TLSQ |5/321|1.56%|4.31%|0.0229|61.11|4|

The search found 7,897 peaks and kept 2,282. Of 1,310 worksheet
marks 1,235 matched (94.27% recall, 54.12% precision). Of the 116
positives, 38 lost at least one mark and 68 had intervening peaks.
The ten survivors were among 1,523 detected windows. Even perfect
ranking of those ten at 321 alerts could yield only 3.12% precision.
Of 312 TLSQ mismatches, 310 lacked a corresponding eligible worksheet
window and two matched Other. Missing annotations can contribute.
The supplied-time test used 635 windows (519 Other, 84 ABAB, 32 ABBA).
It is a comparison under easier conditions.

## Cluster and direction checks

Hits / alerts per #914 activity cluster. The per-segment rules have
identical totals within every cluster, so removing any cluster leaves
zero precision difference. Five clusters supplied alerts. All belong
to the same day.

| Cluster | Segments | Positives | Supplied | Each per-segment rule | Pooled TLS | Pooled TLSQ |
|---|---:|---:|---:|---:|---:|---:|
|0|36|45|41/41|3/165|3/130|2/135|
|1|22|4|4/5|0/4|0/40|0/36|
|2|27|29|26/26|1/99|0/75|1/79|
|3|18|6|6/6|0/5|0/27|0/24|
|4|1|0|0/0|0/0|0/0|0/0|
|5|44|32|28/31|5/48|2/49|2/47|

Restricted to joined segments, the three per-segment rules recovered
9/158 each. Pooled TLS gave 5/148 and pooled TLSQ 5/142. Supplied
times gave 105/106. No single-clip segment contained a positive.

After prediction, the #914 stereo diagnostic found median delay
differences ≥4 µs for 42 of 45 distinct positive row pairs, smaller
for two and unavailable for one. Each search rule recovered only
pairs in the first stratum. Supplied times recovered at least one
window from every pair. The diagnostic shares channel one and the
annotated times. Different directions cannot verify individual
identity. A stronger test needs continuous recordings on other
receivers and independent annotation of extra peaks.

## Replay and run log

Use Python 3.11.6 with NumPy 2.3.5, SciPy 1.17.1, SoundFile 0.13.1
and xlrd 2.0.2. Place S04, Remote, S07 and S19A under the input
root. Use [#1472](https://github.com/alitsvin/whales2human/blob/cb5466deb0b5217f1fb488a4be9c5afc86b308c1/experiments/id_bootstrap.py)
with its manifests, [#1477](https://github.com/alitsvin/whales2human/blob/e70c8a0ba80d85579ad9b5f3e0ad8e9fb7d1875b/experiments/id_detector.py),
[#1480](https://github.com/alitsvin/whales2human/blob/1bd77d7244796f0e0054042b70f0cf2027956456/experiments/id_clutter.py)
and [#1486](https://github.com/alitsvin/whales2human/blob/afc03b405c923e9be3504f6087ff5583a35dc317/experiments/id_window.py).
The script checks their digests, verifies the data against the manifests,
and prints each cluster and direction check.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_transfer.py ../inputs \
  ../research-id-bootstrap/experiments/id_bootstrap.py \
  ../research-id-detector/experiments/id_detector.py \
  ../research-id-clutter/experiments/id_clutter.py \
  ../research-id-window/experiments/id_window.py
```

Selected output from the local run

```text
inputs verified: 220 files
worksheet, detected, matched 5820 7922 4109
Remote training [3836  212   36]
raw retained test 7897 2282 1523
reference Counter({'marks': 1310, 'matched': 1235, 'interrupted': 68, 'missing': 38}) [519  84  32] intact 10 other losses 0
TLSQ pairs, gained, lost 5 1 1
```

A second full run reproduced the counts. It checked the number of
matched peaks by direct sample distances in every segment and compared
each baseline classification with the pinned S04 predictor.
