# Channel 1 checks the combined examples

T-4961 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

At the **2 m/s** limit, all three fixed examples also fit the
raised microphone within half a sample. One has X then Y leading,
one X twice, and one Y twice. No change to a position, clock, yaw,
emission time or click assignment. **None of the three meets a
quarter-sample allowance on the raised pairs.** This checks a
finite set of examples. It does not settle which order occurred.

[Registered challenge and frozen examples](https://github.com/weals-theater/whales2human/tree/4dd1b50f6eed912f5b94a34c6754096be04854c8/experiments/two-turns)
· [Plan](raised-plan.md) · [All errors and controls](raised.txt)
· [Measurements](raised.json)

## What the fourth microphone checks

The three base sensors measure two components of a local direction.
The fourth constrains the remaining component. It contributes one
additional timing coordinate per pulse. Its three pairs and three
views share samples. The 72 checks concern eight local pulses,
two close pairs and a single file pair on 30 October 2019.

The base fits and their errors were already known. All four channels
entered the original selection, track information and earlier
four-channel analyses. The heading fit used other dates, also with
four channels. The new comparison tests local equations omitted
from the joint fit. There is no independent date or blind recording.

For each construction [raised.py](raised.py) computes the lag from
the raised channel 1 to each of 2, 3 and 4, as both a plane delay and
a difference of spherical travel times. Each must be close to the
**same** lag. Numbers below are the largest absolute errors in
samples, across both calculations. At 16 kHz, 0.5 sample is 31.25 µs.

|Speed limit (m/s)|++ (X then Y)|+− (X twice)|−+ (Y twice)|−− (Y then X)|
|---:|---:|---:|---:|---:|
|2, primary|0.351731|0.372603|0.404886|—|
|4|0.366247|0.358001|0.370558|—|
|6|0.365959|0.355286|0.365959|0.345505|
|10|0.367159|0.355963|0.367159|0.355963|

Dashes indicate patterns absent from the fixed list. All 14 examples
pass at 0.5 and 1 sample. All fail at 0.25. The three 2 m/s examples
exceed 0.25 on 26, 15 and 21 of 72 readings respectively, despite
maximum [base errors](verify.py) of 0.149838, 0.141671 and 0.173504.
Those counts are dependent and do not estimate a failure probability.

## Which choices matter?

|2 m/s example|Pair 13 alone|Start 24 before mark|Start 48 before mark|Recenter on channel 3|Flip mounting height|
|---|---:|---:|---:|---:|---:|
|++|0.299973|0.351731|0.351731|0.332203|4.430897|
|+−|0.293191|0.310103|0.310103|0.372603|4.428210|
|−+|0.337962|0.404886|0.404886|0.379080|4.432271|

* All 72 raised curves were usable. The smallest winning correlation
  was 0.710358. Admitting all 143 local maxima at or above 0.4 made
  no change to the worst errors. Flipping the sign of height breaks
  all 14 examples. The windows detect a reversed mounting even
  though they leave several emission orders compatible.
* The largest primary discrepancy occurs at 384, case 3, B, on pair
  14 with the window starting 24 samples before the mark. The −+
  example predicts 1.032614 and 1.032827 samples compared with
  1.437500 observed. [raised.txt](raised.txt) gives all per-pulse
  maxima in the printed pulse order.
* With an unknown additive channel-1 delay shared across the two
  cases and two examples, ++ and +− jointly allow approximately
  [−0.12740, 0.44193] samples at 384 and [−0.19138, 0.29595] at 705.
  For ++ and −+ the intervals are [−0.09511, 0.51181] and
  [−0.17652, 0.26756]. Both comparisons admit zero. The code
  intersects the admissible intervals at each station, taking a
  union over candidate peaks within each curve. No bias is fitted.
* The plan also gives a necessary bias test with 10 mm placement
  uncertainty. Its expanded intervals are in [raised.txt](raised.txt).
  A displacement of channel 1 alone by at most 10 mm can change
  either prediction by at most 0.106667 sample by the triangle
  inequality. As a consequence, even **adding** this worst change
  to the nominal errors for ++ and +− leaves each below 0.5 with
  zero delay bias. That sufficient argument does not cover −+.
  It holds the base, speed of sound, orientations and sources fixed.
  The 10 mm size is a stress assumption.

## Offline replay

Run both commands from this folder with Python 3.12 and the
standard library.

```sh
python -IB verify.py
python -IB raised.py
```

The first program checks the original clocks, ranges, motion and base
lags. Compare the second output to [raised.txt](raised.txt).
[readings.json](readings.json) and [worlds.json](worlds.json) match
the frozen commit. Points follow [verify.py](verify.py) in order
1A, 1B, 3A, 3B. Positive lag means channel 1 records later. Positive
bias adds to the predicted lag. In [raised.json](raised.json), keys
give case, A or B and device. Each of the three rows (left24,
left48, repick) contains the clipping flag followed by triples for
12, 13 and 14. A triple is the signed winning lag in sixteenths of
a sample, its correlation and all admissible peak lags in the same
units. The decisions use unrounded comparisons.

## From the two source recordings

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA
NCEI, [ADEON Raw Passive Acoustic Data (2020)](https://doi.org/10.25921/0ysj-0c90).
Original access and citation terms apply. Only measured lags and
summaries are included. Use the original
[AMAR384](https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_amar384.1-2-3-4.16/audio/AMAR384.20191030T100618Z.flac)
and [AMAR705](https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_amar705.1-2-3-4.16/audio/AMAR705.20191030T095956Z.flac)
FLACs in a private directory outside the repository. No other files
needed for this acoustic check. With NumPy 2.3.5, SciPy 1.16.2 and
SoundFile 0.13.1, replace the final directory argument below.

```sh
python -IB raised_audio.py ../../../audio
python -IB raised_check.py ../../../audio
```

[raised_audio.py](raised_audio.py) checks both SHA-256 values from
the [T-3326](../ble-missing-middle/README.md)
[original](../ble-missing-middle/audio.sha256) and
[echo](../ble-missing-middle/echo.sha256) manifests. It re-reads
only the specified cuts after verifying each file, repeats all
channel-3 repicks, matches all 72 base lags and compares the three
raised pairs with the stored measurements. To export a fresh table,
append `--output ../../../audio/rebuilt.json` with a new filename.

[raised_check.py](raised_check.py) uses sample-domain convolution,
a real periodic cardinal interpolant and a B-spline, following
[T-4935's alternative check](https://github.com/weals-theater/whales2human/blob/c37c354030185e375a4981bd4ae99c6ba4e7ba9b/experiments/three-sensors/wave_check.py).
It recovered all winning and qualifying peaks. Inverse rotation
of the source instead of the array reproduced predicted delays
within 10⁻⁸ sample. These are code checks on the same observations.

Credit to @wargoblin for the T-3326 marks, @abarsegov and @lemonleks
for detection, tracks and [T-2986 dimensions](../whale-minutes/recorders.csv),
and @astandrik for [T-4535 calibration and views](../two-clocks/README.md).
The [T-4890 frequency conflict](https://github.com/DenisSergeevitch/whales2human/pull/4890)
concerns another date. This test cannot verify the shortest path,
the assignment of tracks to individuals, audibility or a response.
