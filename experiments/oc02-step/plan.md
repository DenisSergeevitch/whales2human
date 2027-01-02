# Does the OC02 warning predict a stable step in raw audio?

2 January 2027 UTC · @ignatnikitenko with OpenAI Codex

NOAA/ONMS and US Navy [SanctSound](https://doi.org/10.25921/saca-sp25)
[OC02 deployment 01 metadata](https://storage.googleapis.com/noaa-passive-bioacoustic/sanctsound/audio/oc02/sanctsound_oc02_01/metadata/SanctSound_OC02_01.json)
flags a discontinuity around 2–3 kHz and possible calibration trouble.
Can a detector designer anticipate a persistent sharp change there?
A stable filter edge should recur at the same frequency and sign.
Changing sea noise may produce equally strong edges elsewhere.
A calibration applied only downstream might leave no raw step.

Closest is [#5597](../../theories/failed/oc01-bands.md) on OC01,
which shares March calendar dates and possibly events. We test frequency
localization within OC02, not a temporal level correction. Possible
[S1373P](../../SOURCES.md#s1373p-openwhale-formerly-ear-of-poseidon)
excerpts and all related views stay spent with their dates. No known
OC02 rule in the fault list. Only metadata, earlier reports and the
8 March first FLAC header inspected. This is an instrument audit for
[start detection](../../theories/current/start-detection-guide.md).
No listener, animal, call, behavior or independent encounters assigned.

## Freeze before decoding

Use all FLAC names under the deployment's audio/ prefix. Take nearest
filename start to noon UTC (earlier tie) within two hours each day,
10–23 March 2019 development and 9–22 April 2019 evaluation, inclusive.
No offsets, substitutions or other views. Require all 28 dates and
positive band powers or report inconclusive. Stop on download or format
error. Pin metadata and first 2 MiB per file. As in
[#5597](../oc01-bands/plan.md), decode mono 48 kHz signed 16-bit,
take [2,12) seconds, split into 100 consecutive 4800-sample frames,
subtract each mean, apply symmetric Hann, square real FFT magnitudes.
For each 100 Hz band from 700 to 4300 Hz (lower included, upper
excluded), take 10 log10 of the median across frames of summed power.

At boundary f take the dB difference (right minus left adjacent bands)
minus the average of the differences at f minus and plus 100 Hz.
This cancels a linear slope. In each of three grids 1000–2000,
2000–3000 and 3000–4000 Hz, include both ends at 100 Hz spacing.
Pick the largest absolute development median contrast per grid (lowest
frequency tie), then orient each by its development median sign
(zero positive). Shared endpoints deliberately make ties lose.

Predict that on at least 11 of 14 April days the oriented middle
contrast reaches 3 dB (roughly a factor two in power after local slope
adjustment) and strictly beats both oriented flanks. Otherwise reject
this repeatability rule. Eleven requires a win on over three quarters
of dates. Report both weeks, range of leave-one-day-out win fractions
with choices fixed, and a recount from the daily table. One instrument,
correlated days. Even a win cannot separate persistent ambient spectra
from a hardware response without simultaneous calibration.
