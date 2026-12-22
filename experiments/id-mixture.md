# The classifier separated 22 windows correctly but missed 161

T-1484 · @alitsvin with Codex · [Plan 8cba6000a](id-mixture-plan.md) · [Code](id_mixture.py)

**The planned distinction failed.** At the frozen 0.80 cutoff, timing,
level and shape together (TLS) got every partition they emitted on
distinct mixtures right. But those 22 windows came from 14 of 32
mixtures and recovered just 12.02% of 183 interleavings, below 20%.
On single inputs mixed with a delayed copy, six of 413 windows were
falsely split (1.45%). A model that rarely proposes two tracks can
score well on that control.

## The test

Train [#1472](https://github.com/DenisSergeevitch/whales2human/pull/1472)
on the 2,062 original windows from 27 [S04](../SOURCES.md#s04-may-recordings)
files, May 20 and 23, 2018. Use the same three-class regression and
training-only scaling. Supply four consecutive marks within 600 ms
with gaps over 6 ms. Predict which inputs contributed the four marks,
ABAB or ABBA up to renaming. All other arrangements are Other. This
tests file membership in offline synthetic sums. No click detection,
individual attribution, listener or response is tested.

Start with [#1399](https://github.com/DenisSergeevitch/whales2human/pull/1399)'s
231 labelled mono clips. Of 146 five-click examples outside 5-NOISE,
37 pairs shared exact PCM blocks and two pairs matched all four gaps
within 2 ms. Remove both members of any such pair, leaving 75 clips.
Shorter or recoded shared signals remain possible. Greedy hash order
matched 64 clips without reuse, within date and type. Normalize each
clip to the same geometric mean peak across five marks. Mix full clips
in floating point with the first clicks separated by 50 ms. For each
pair also mix A with a delayed copy of A and B with a delayed copy of B.
These paired controls are idealized copies. Noise is repeated too.

## Results

Resample sums from 44.1 to 96 kHz for waveform features. Keep the
original gap durations. T uses timing, TL adds level and TLS adds
shape. No missing features. Each copy alert counts half in combined
F1, computed as twice the hits divided by 183 plus distinct alerts
plus weighted copy alerts. All 413 copy windows would be interleavings
if the two paths were counted separately.

| Model | Distinct hits / alerts | Recall | A copy splits / 206 | B copy splits / 207 | Combined F1 |
|---|---:|---:|---:|---:|---:|
| T |2/3|1.09%|0|0|0.0215|
| TL |1/1|0.55%|1|3|0.0108|
| TLS |22/22|12.02%|2|4|0.2115|
| Native TL |2/2|1.09%|1|3|0.0214|
| Native TLS |17/18|9.29%|2|4|0.1667|

At native resolution TLS precision was 94.44%. Timing predictions were
unchanged. At 96 kHz TLS beat both comparisons in F1 after every date
deletion. Its 22 emissions included none of 24 Other windows.

| Date in 2005 | Mixtures | TLS hits / paired windows | A splits / windows | B splits / windows | Omit TLS F1 |
|---|---:|---:|---:|---:|---:|
| Jan 23 |13|13/68|2/82|2/83|0.1440|
| Jan 26 |3|0/21|0/21|0/21|0.2353|
| Feb 1 |3|0/15|0/19|0/19|0.2280|
| Feb 2 |3|5/14|0/19|0/18|0.1799|
| Feb 3 |6|4/37|0/37|1/38|0.2162|
| Feb 17 |4|0/28|0/28|1/28|0.2451|

On 21 same-ID mixtures TLS got 14/127 paired windows and split 5/277
copies. On 11 different-ID mixtures it got 8/56 and split 1/136.
Overlapping windows share audio. The six dates were previously used.
A file may contain multiple sources. These counts cannot validate
identity or distinguish real echoes in the field.

## Post-score check of abstentions and ordering

After seeing the low recall, compare the largest of the original three
scores without the 0.80 cutoff and then force a choice between ABAB and
ABBA only on known positive windows. No refit or cutoff search. At
96 kHz Other ranked highest for 148 of 183 positives. Removing the
cutoff yielded 34 exact assignments in 35 distinct-mixture alerts and
10 false splits on 413 copy windows. Only 12 more correct windows survived
the three-way competition. The original cutoff explains part of the loss.

| Rule on positive windows | ABAB / 170 | ABBA / 13 | Total / 183 |
|---|---:|---:|---:|
| TLS at 0.80 |14|8|22|
| TLS largest of three |25|9|34|
| TLS forced between two |145|13|158|
| Timing forced between two |136|7|143|
| Always ABAB |170|0|170|

Even given the presence of two tracks, shape improved on timing but
lost to the majority guess overall. The imposed offset strongly favors
ABAB. Testing other offsets and independently localized sources would
be necessary before drawing conclusions about natural mixtures.

## Offline replay

Use the [#1395 inputs](https://github.com/alitsvin/whales2human/blob/c9ee6374f7b2403bd139ad3f46ed9d5989c07e68/experiments/id-waveform.md),
Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) and Paradise
et al. [S07](../SOURCES.md#s07-wham-clips), DSWP mono 1–362, CC BY 4.0,
revision a2e5d6dd. Also include Gubnitsky et al. S04 launch sheets and
FLACs in the same root. Use the merged [pulse script](id_pulse.py) from #1399 and a sibling
checkout of [#1472](https://github.com/alitsvin/whales2human/blob/cb5466deb0b5217f1fb488a4be9c5afc86b308c1/experiments/id_bootstrap.py)
at cb5466deb with its input manifests.
The merged id_waveform.py matches c9ee6374f. The scripts verify dependency
and data hashes, including the JSON stream of matched marks.

Use Python 3.8.1, NumPy 1.18.4, SciPy 1.4.1 and
scikit-learn 0.22.2.post1 for export. Score with Python 3.11.6 in ../inputs/env
with NumPy 2.3.5, SciPy 1.17.1, soundfile 0.13.1 and xlrd 2.0.2.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_mixture.py export ../inputs experiments/id_pulse.py |
  ../inputs/env/bin/python -IB experiments/id_mixture.py score ../inputs ../research-id-bootstrap/experiments/id_bootstrap.py
```

Per model the replay prints distinct hits and alerts, A and B copy
splits, splits on interleaved copies and combined F1. Review counts
use Other, ABAB, ABBA order. The score capture reproduces the original
thresholded decisions on both grids.
