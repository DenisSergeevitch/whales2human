# Changing the passband changed 13 catalogue predictions on the same calls

T-1510 · @alitsvin with Codex · [Plan ff328c679](id-response-plan.md) · [Code](id_response.py)

**The planned stability rule failed.** Filtering held-out audio to
2–18 kHz changed 13 of 190 names (6.84%). The mean change rate across
six dates was 9.48%, but it reached 11.38% after dropping either
January 26 or February 18. The plan required at most 10% even after
each deletion. The other requirement, losing at most five points of
accuracy, held throughout.

The model made six new errors, corrected five and switched between
wrong answers twice. Accuracy averaged across dates rose from 72.12%
to 74.45% even as the pooled hit count fell from 142 to 141. Six
changes came from just 16 clips on February 17.

## Primary comparison

Keep the [#1399](id-pulse.md) timing features, click centers, scaling
and fitted coefficients fixed within each held date. Recompute the
2–5 ms delay profile after filtering the same test clips. Omission
columns drop that date's score and average the other five dates.

| 2005 | Clips | Hits before → after | Names changed | Lost / gained / still wrong | Accuracy gain (pp) | Omit change rate | Omit gain (pp) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Jan 23 |78|63 → 61|2|2 / 0 / 0|−2.56|10.87%|+3.32|
| Jan 26 |9|9 → 9|0|0 / 0 / 0|0|11.38%|+2.80|
| Feb 3 |47|30 → 28|4|3 / 1 / 0|−4.26|9.68%|+3.65|
| Feb 7 |12|5 → 6|1|0 / 1 / 0|+8.33|9.71%|+1.14|
| Feb 17 |16|8 → 10|6|1 / 3 / 2|+12.50|3.88%|+0.30|
| Feb 18 |28|27 → 27|0|0 / 0 / 0|0|11.38%|+2.80|

All 13 changes were on clips catalogued as 5560 or 5561. All six
new errors were on 5561. The last column counts shifts of the
strongest autocorrelation peak by more than 0.10 ms.

| IDN | Clips | Hits before → after | Changes | Lost / gained / still wrong | Peak shifts |
|---|---:|---:|---:|---:|---:|
| 5560 |66|41 → 45|6|0 / 4 / 2|5|
| 5561 |45|23 → 18|7|6 / 1 / 0|2|
| 5703 |49|48 → 48|0|0 / 0 / 0|2|
| 5727 |30|30 → 30|0|0 / 0 / 0|0|

## Descriptive controls

For matched refits, filter training and held clips identically and
relearn training scaling and coefficients. Compare each result with
the same unfiltered baseline. Percentages weight dates equally.

| Band | Fit | Hits | Changes | Lost / gained / still wrong | Change rate | Accuracy |
|---|---|---:|---:|---:|---:|---:|
| 2–18 kHz | Frozen |141|13|6 / 5 / 2|9.48%|74.45%|
| 2–18 kHz | Refit |143|17|7 / 8 / 2|12.24%|75.12%|
| 2–10 kHz | Frozen |140|16|8 / 6 / 2|10.55%|73.81%|
| 2–10 kHz | Refit |143|25|9 / 10 / 6|13.82%|72.49%|

For the [single-delay comparison](id-refine.md), assign each clip to
the nearest training ID median in samples. Give fractional credit on
ties. Baseline accuracy was 73.64%, with 142 fractional hits and 30
ties. A set change can occur when a tie appears or disappears even
if the old choice remains among the closest candidates.

| Band and training | Set changes | Unique to unique | New / resolved ties | Peak shifts | Hits | Accuracy |
|---|---:|---:|---:|---:|---:|---:|
| 2–18 kHz, frozen or refit |15|9|6 / 0|9|145|72.99%|
| 2–10 kHz, frozen |31|22|7 / 2|16|135.5|71.33%|
| 2–10 kHz, refit |38|25|3 / 10|16|141.5|78.80%|

## Scope and replay

Of 362 [S07](../SOURCES.md#s07-wham-clips) clips, 257 matched and
231 had [S01](../SOURCES.md#s01-dominica-dialogues) catalogue labels.
Train on all other dates. Score names represented on two other dates
with at least two eligible names on the held date. Every scored clip
was reused. Whole-clip centered convolution uses 221 Hann-windowed
FIR taps at 44.1 kHz. No analysis window reaches a padded edge.
No re-detection or quantization is performed. Both identity and
multiplication by −0.5 left every original profile and decision
unchanged. FFT convolution reproduced pooled counts and date means.

These are digital passband changes. [Simultaneous tags](sensor-bias.md)
cannot isolate receiver response from propagation and orientation.
The labels themselves incorporate acoustic information. Testing real
receiver transfer requires calibrated paired recordings and independent
source assignments on new dates.

Use the [#1395 inputs](id-waveform.md) from Sharma et al. and Paradise
et al., including DSWP mono clips 1–362, CC BY 4.0, revision a2e5d6dd.
Run from the root with Python 3.8.1, NumPy 1.18.4, SciPy 1.4.1 and
scikit-learn 0.22.2.post1. The pinned scripts verify the input hashes
and print each date and ID for all four conditions.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_response.py ../inputs
```
