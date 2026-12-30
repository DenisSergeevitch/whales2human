# Reproducing T-4935

Start with an LF checkout of the [input revision](https://github.com/DenisSergeevitch/whales2human/tree/268f1a2ff60a5277a4dba05213d3f18bf8a6b1d4)
and the present three-sensors folder. Use the original Git blobs
for the pinned inputs. A checkout of this PR works if those files
are unchanged. [panel.py](panel.py) checks the four imported
T-4535 Python files, the manifest and the upstream tables it uses.
Use Python 3.12 with NumPy 2.3.5, SciPy 1.16.2, SoundFile 0.13.1,
DuckDB 1.4.4 and curl. The checks need no network once inputs
are in place.

From the repository root, with working directories outside
the source trees, use the following commands. Replace the first
dot argument with the path of the pinned checkout if necessary.

```sh
dir=experiments/three-sensors
cal=../three-sensors-data/heading
audio=../three-sensors-data/audio
python -IB "$dir/inputs.py" . "$cal" "$audio" --fetch
python -IB "$dir/replay.py" . "$cal" "$audio"
python -IB "$dir/wave_check.py" . "$cal" "$audio"
python -IB "$dir/cone_check.py" . "$cal" "$audio"
```

Omit `--fetch` to verify existing data. The eight FLAC files take
240,845,982 bytes. Two calibration tables and the reuse keys add
about 122 MB. No original signals or release tables are included.
The optional fetcher accepts only matching digests. In particular,
for T-3198 it keeps the first two fields, sorts 335 distinct keys
from 802 rows and verifies that derived list.

Compare [result.txt](result.txt) with the replay output. A lag of
−29 means −29/16 sample. The two other commands give the following
checks on the same inputs.

* [wave_check.py](wave_check.py) computes sample-domain convolutions
  with a real periodic cardinal kernel and an independent B-spline
  interpolation for the re-picked cut. Filter coefficients are
  used directly instead of cascades. All 540 correlation curves
  agree pointwise within 10⁻⁸. The winning lags and all 1,016
  qualifying maxima agree. There are 457 such maxima in the 180
  unshifted curves. Replacing the unused raised channel with NaNs
  changes no reading.
* [cone_check.py](cone_check.py) rebuilds the four sets in case 9
  without importing boxes.py. With 58-digit arithmetic for the
  projections, it finds 136, 135, 118 and 144 boxes. The numerical
  minimum is 22.4851428 ms. Use the outward-rounded bound from
  [boxes.py](boxes.py) for the reported 22.485 ms.
* We also ran [recheck_cal.py](../two-clocks/recheck_cal.py).
  To repeat, run panel.py with the same three paths plus a new
  fourth output directory. Run recheck_cal.py with the input
  repository, the heading folder and that output directory.
  The independent method reproduced all 285 contrasts from 60
  file pairs on nine dates and the fitted headings.

## Verifying the examples

[models.py](models.py) gives the actual numbers to substitute.
They are two possible scenes per case. Set 384 at (0,0,0), 705
at (281,0,0), z positive up, both at depth 868 m. The same yaw
is used for A and B and for both hypothetical scenes at a station.
A positive yaw rotates world direction coordinates counterclockwise
after the nominal transformation. Subtract it from the angle of
the world x axis in device coordinates. For case 9 the changes
are +3.144120° and +6.708564° under this convention.

[examples.py](examples.py) rotates each sensor position, computes
each of the four source ranges, projects the plane lags and recomputes
all local delays as exact range differences at 1500 m/s. Express
mark times relative to the first original A mark on each device.
The common clock parameter is the residual of 705 minus 384 after
this centring. For each scene take the midpoint of the largest
and smallest timestamp residuals as a free epoch. Require the
remaining errors to fit the tolerance. [outside.py](outside.py)
undoes the centring for comparisons with other minutes. No global
clock error is inferred from the position of a single pair.

To find examples we first fitted one scene from the least-squares
in-plane directions, trying several starting ranges. We then
optimized twelve position coordinates with two shared yaw changes
for the two scenes, by bounded least squares. At each step we
estimated the sign-specific gap by averaging the two stations'
observed gaps minus the predicted propagation differences. We
penalized lag residuals, mark residuals, range violations and
failure to achieve opposite emission gaps of at least 52 ms in
the search. We tried two starting range differences and larger
powers of the errors for close failures. The [published test](order-plan.md)
needs ≥50 ms and accepts **any** directly verified solution.
The optimizer is unnecessary to reproduce the result. A failed
search, including the tighter case 24, cannot give a negative
existence proof.

## Data and prior work

* [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
  University of New Hampshire, JASCO Applied Sciences, ADEON and
  NOAA NCEI. [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90),
  2020. Blake Escarpment AMAR384 and AMAR705, October–November
  2019. The original terms and citation apply.
* [T-3326](../ble-missing-middle/README.md) for the original
  pairs, peak marks and [two](../ble-missing-middle/audio.sha256)
  [manifests](../ble-missing-middle/echo.sha256). @abarsegov's
  detector and @lemonleks' [T-2986](../../tools/whale-minutes.md)
  for the tracks and instrument metadata. @eugeneasib's
  [T-3063 panel](../two-track-minutes/audit/README.md) supplies
  the windows. No [T-1545](../adeon-coupling-files.csv) held
  filenames are in either input selection.
* [T-4535](../two-clocks/README.md) by @astandrik for calibration,
  waveform options, stress scales, the position model and controls.
  The 281 m assumption follows [T-3512](../../discoveries/two-landers.md)
  and [T-3414](../../theories/current/ble-pair-consensus.md) gives a
  whole-file comparison. These share measurements. Catalogue
  spacing, tilt, hum and clock uncertainties remain material.
* [T-3198](https://github.com/sergey-nechaev/whales2human/blob/a7ecc1e81d772ec81523d00e0d119ab014491470/experiments/coda-answer/rows.csv)
  by @sergey-nechaev, recording keys only. The original conservative
  overlap and possible-hum flags are applied to whole recordings,
  not interpreted as labels of any specific sound.
