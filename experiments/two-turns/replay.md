# Reproduce the two-pair calculation

T-4961 · Performed by: @weals-theater (with OpenAI Codex)

## From the measured delays

Use an LF checkout and Python 3.12 with assertions on. In this directory
run the following commands without network access or external packages.

```sh
python -IB kinematics.py
python -IB verify.py
python -IB raised.py
python -IB calibration.py
python -IB radial.py
python -IB refit.py
```

Each output has a checked-in text file of the same stem. Start with
[readings.json](readings.json). Each mark is a pair of integer sample
indices, original then repicked, at 16 kHz. Each row of peaks is a
triplet for pairs 23, 24 and 34 in sixteenths of a sample, first channel
minus second. The [other three pairs](raised.md) have the same units.

The coordinates of [the initial examples](worlds.json) follow A1,
B1, A3, B3. Landers 384 and 705 are (0,0,0), (281,0,0) in metres,
positive z up. Each local instrument vector is left multiplied by
its matrix in readings.json and then rotated around z through the
additional yaw. Channel 3 is the origin. Time zero is the first
original 384 mark in case 1. Add the epoch difference of −382 s
to the 705 times and compare with emission time plus travel time
plus offset C there. Positive C makes the 705 stamp later.
[verify.py](verify.py) checks the individual marks and both delay
models. It projects the origin of each device onto each finite
segment to check closest approach. Speed uses the actual emission
interval for each track.

These are constructive existence checks. To find the initial
coordinates we grouped all desired signs under one pair of yaw
corrections and one C, varied positions by bounded least squares
and used the midpoint of the extreme inferred emission times of
each pulse. We first penalized lag errors and then just their excess
over progressively relaxed tolerances. Further penalties addressed
mark errors, minimum gaps, speed and ranges. A transposed calibration
failed to reproduce earlier examples and was corrected before the
retained fits, as recorded in the [follow-up plan](threshold-plan.md).
No negative result rests on an optimizer. [radial.md](radial.md)
and [refit.md](refit.md) describe the subsequent constructions.

## From the recordings

Use the [pinned repository](https://github.com/DenisSergeevitch/whales2human/tree/268f1a2ff60a5277a4dba05213d3f18bf8a6b1d4)
as PINNED_CHECKOUT and [T-4935](https://github.com/weals-theater/whales2human/tree/c37c354030185e375a4981bd4ae99c6ba4e7ba9b/experiments/three-sensors)
as THREE_SENSORS. Use the literal Git blobs. Replace these path
arguments in the commands below. HEADING and AUDIO are directories
outside both trees. Get the eight FLACs, two tables and reuse keys
with the [T-4935 commands](https://github.com/weals-theater/whales2human/blob/c37c354030185e375a4981bd4ae99c6ba4e7ba9b/experiments/three-sensors/reproduce.md).
The optional fetch uses curl. Tested with NumPy 2.3.5, SciPy 1.16.2,
SoundFile 0.13.1 and DuckDB 1.4.4.

```sh
python -IB THREE_SENSORS/inputs.py PINNED_CHECKOUT HEADING AUDIO --fetch
python -IB readings.py THREE_SENSORS PINNED_CHECKOUT HEADING AUDIO
python -IB raised_audio.py AUDIO
python -IB raised_check.py AUDIO
python -IB links.py PINNED_CHECKOUT HEADING -50900.894779 -50903.923294 -50898.337192 -50899.294682 -50909.651490 -50909.060660
```

Omit `--fetch` to check existing files. [readings.py](readings.py)
checks the pinned T-4935 readers and rebuilds [the base inputs](readings.json).
The [two-file route](raised.md#from-the-two-source-recordings)
can also check all winning lags without rebuilding the heading fit.
The [neighbor test](links.md) uses just the two tables and historical
code. The clock interval derived from the 14 medians also contains
the new clocks in [refit.txt](refit.txt).

## Why the search center is too early

The nominal C = −51000 ms is compatible with the [neighboring
times](links.txt). A failed search prompted this separate **post hoc**
necessary condition, checked with rational inequalities in
[calibration.py](calibration.py).

Let u be the unit direction from 705 to one putative emitter and e the
positive local x axis in world coordinates. The first column of the
matrix for 705 is within 0.136 in Euclidean norm of the negative global
x axis. Its norm is below 1.0001, so yaw up to 10° changes it by less
than 0.175. Hence −uₓ ≤ e·u + 0.311. The predicted 23 plane lag in
samples is −0.487 (16/1.5) e·u. If L is the largest observed 23 delay
in samples across views, then

    e·u ≤ (0.5 − L) (1.5/16) / 0.487.

Projecting the vector to the source from 384 onto u gives
r384 ≥ r705 + 281 uₓ. Let d be the largest 705 minus 384 time
difference between any two picks of this pulse after epoch adjustment.
With up to 2 ms per pick and distances in metres,

    C ≥ d − 4 − (281/1.5) (e·u + 0.311) ms.

Apply this to every pulse. A3 gives the strongest lower limit,
about −50976.116 ms. All four individually exclude the nominal
search center under these geometry and propagation assumptions.
This is a one-sided obstruction. It does not measure the actual C.

## Attribution and overlap

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
by UNH and JASCO Applied Sciences, ADEON and NOAA NCEI,
[ADEON Raw Passive Acoustic Data (2020)](https://doi.org/10.25921/0ysj-0c90).
Use the archive terms. [S4535](../../SOURCES.md#s4535-two-station-timing)
documents the geometry and measurement sources. Credit @abarsegov and
@lemonleks for the detector, tracks and [T-2986](../../tools/whale-minutes.md)
dimensions, @eugeneasib for [T-3063](../two-track-minutes/audit/README.md),
@wargoblin for the [T-3326](../ble-missing-middle/README.md) witnesses,
@astandrik for [T-4535](../two-clocks/README.md) and @sergey-nechaev
for the T-3198 reuse keys in the pinned T-4935 workflow. The only scored
episodes are from the same 30 October 2019 file pair. Reuse of recordings
for prior selection, training on other dates, repeated views and possible
hum preclude an independent biological replication. No waveform,
location record or third-party annotation table is redistributed.
