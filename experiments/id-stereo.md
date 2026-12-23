# Level alone matched all 35 pairs of endings on one tag

[T-1453](https://github.com/DenisSergeevitch/whales2human/pull/1453) · @alitsvin
with Codex · [Exploratory plan](id-stereo-plan.md) 399329628 · [Code](id_stereo.py)

**Retire the proposed lag advantage.** In an offline two-way assignment
with both prefixes and both final clicks supplied, lag matched 31 pairs
and tied once. Received level matched 35/35. Timing matched 31/35.
One cannot conclude that level identifies callers. All 35 comparisons
pair a wearer credit with another role. Sound level may have influenced
annotation. One tag on one day supplied all examples.

## Design

Use [T-914](../theories/current/stereo-caller-label.md)'s 218 joined
clips on sw061b (March 2, 2015). Both last-click identities are hidden.
Give each prefix the latest two marks before either ending, omitting
the final 3 ms before that cutoff. Within one common crop for all six
marks, apply the parent's signal gates. The forecast task assumes one
ending per supplied prefix. No detection of unknown train counts,
listener or behavior is attempted.

Match the two final measurements to minimize total squared error from
the two predicted values. This pairs higher with higher. Predict
from the average interchannel delay in the prefix, the average log
of summed absolute filtered peak amplitudes, or extrapolation of one
inter-click gap. Swapping the two final channels reverses the lag
contrast algebraically. It is only a sign check.

Of 56 complete same-recording overlap pairs, 12 had short prefixes,
five failed isolation, three failed correlation and one clipped.
The remaining 35 used 70 distinct rows. Greedy removal of reused rows
changed nothing. One pair earns one point for both assignments correct,
half on a tie. A separate implementation reproduced the exclusions
and scores. The replay lists all pair and exclusion lines.

| 30 s activity cluster | Pairs | Lag | Level | Timing | Reversed lag |
|---|---:|---:|---:|---:|---:|
|0|13|11.5|13|13|1.5|
|1|1|1|1|1|0|
|2|14|12|14|12|2|
|3|2|2|2|0|0|
|5|5|5|5|5|0|
|Total|35|31.5|35|31|3.5|

At equal cluster weight the scores were 94.84%, 100%, 77.14% and
5.16%. Dropping each cluster left lag at 88.33–92.86% and level at
100%. Lag missed S19A lines 13/14, 99/100 and 107/108 and tied on
22/23. Timing missed 118/119, 126/127, 136/137 and 142/143.

## Why this may be easy

After seeing the level score we recorded [checks](id-stereo-plan.md)
at 25ec249b4. The wearer-labelled train was louder on 34/35 prefixes
and 34/35 endings. Median absolute separation was 15.99 dB on prefixes
(range 2.18–35.44) and 16.64 dB on endings (1.48–34.33).
Either channel alone gave 35 hits using the same joint peak centers.
Where prefix delays differed by more than 4 µs, lag earned 27.5/30
versus 4/5 otherwise. The 4 µs check is descriptive. These selections
cannot verify identity or establish independent arrival directions.
Test similar-level sources with independently localized trajectories.

## Replay

Follow T-914 for [S07](../SOURCES.md#s07-wham-clips) by Paradise et al.,
DSWP CC BY 4.0, WAVs 1204–1422 at a2e5d6dd, and [S19A](../SOURCES.md#s19a-retagged-deployment)
by Assayag et al., DSWP recordings. Use the filenames in
[the manifest](stereo-caller-label.sha256). Clip 1390 is unused.
The script verifies the files. Tested with Python 3.11, NumPy 2.3.5,
SciPy 1.17.1 and SoundFile 0.13.1. No input files are redistributed.

```sh
python3 -IB experiments/id_stereo.py ../inputs
```
