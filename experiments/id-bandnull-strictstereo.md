# The strict timing screen retains no S07 proposals

On each stereo channel the [#3306 detector and RMS split](https://github.com/alitsvin/whales2human/blob/df756b02454c8374e69d5b9a6292fbcef3889285/experiments/id-centre-strictagree.py) produced exactly one multi-peak proposal per eligible crop. **All 215 proposals per channel contained more than seven peaks.** None even matched the target count. The [#579 timing screen](quiet-plan.md) therefore issued nothing. Precision after screening is undefined.

[Plan](id-bandnull-strictstereo-plan.md) · [Code](id-bandnull-strictstereo.py) · [Anchor audit](id-bandnull-strictstereo-support.csv) · [Channel, REC and control counts](id-bandnull-strictstereo.csv)

## Alignment first

The inferred [#914 join](../theories/current/stereo-caller-label.md) uses S19A lines 2–219 sorted by first appearance of REC, Whale and line, mapped to WAVs 1204–1422 except 1390. All 219 waveform digests were checked. All 218 linked lengths agree with Duration plus one second within two native samples. Three incomplete interval lists were excluded. On 215 complete rows, interior marks reconstructed from 0.5 s plus cumulative intervals had larger raw absolute peaks within ±2 ms than a 30 ms earlier control. The median paired advantage across per-crop medians was 0.267 and 0.264 of full scale on channels one and two. This supports the nominal alignment in aggregate. The release lacks a verified per-file crosswalk.

Unlike [#1453](id-stereo.md) with supplied endings and the planted endings in [#3235](https://github.com/DenisSergeevitch/whales2human/pull/3235), this test searches complete crops without feeding the target into detection. Resample each channel from 120 to 96 kHz, apply the 24× local noise and 10 ms suppression rule, 0.55 s gap and single inclusive Ward split on log RMS. The timing screen requires 4–7 peaks, every gap 60–450 ms and total span at most 2 s. Exact recovery requires equal count and every ordered time within ±2 ms.

## Why the control cannot resolve specificity

| Channel | Peaks | Matched marks / 1,294 | Fully covered / 215 | Any exact | Sole output exact | Reversed intervals exact |
|---|---:|---:|---:|---:|---:|---:|
| 1 |4,953|1,243|177|0|0|0|
| 2 |4,962|1,245|179|0|0|0|

Reversing intervals preserves endpoints. Even among the 213 crops with a changed interior position beyond tolerance, the count mismatch alone precludes either match. The earliest complete crop in each connected nominal time component (5 ms padding per side) leaves 147 crops. Of those, 126 and 127 are fully covered, again with zero matches. Nominal components do not certify independent recordings.

After observing zero recovery we counted detection coverage and individual screen failures without changing any decision. Only two proposals per channel pass the gap restriction alone and 139 pass duration alone. The table repeats these raw diagnostics on both output modes. Whole-crop filtering includes the boundaries. Short crops with fixed margins and partially filled noise blocks can create edge effects that differ from continuous Remote audio. This test neither removes edge peaks nor attributes the failures to them. Extra peaks may include genuine sounds. These are paired channels from one previously studied sw061b deployment on March 2, 2015. No source or independent encounter follows.

## Replay

Python 3.11, NumPy, SciPy, soundfile and xlrd. Use [S07 WhAM](../SOURCES.md#s07-wham-clips) by Paradise et al. and DSWP (CC BY 4.0), [S19A](../SOURCES.md#s19a-retagged-deployment) from Assayag et al. as S19A/retagged.csv, and Git object 134c8a46e for the manifest. Pass the pinned parent script above. Only aggregate outputs are saved.

```sh
python3 -IB experiments/id-bandnull-strictstereo.py ../inputs experiments/id-centre-strictagree.py
git diff --exit-code -- experiments/id-bandnull-strictstereo*.csv
```
