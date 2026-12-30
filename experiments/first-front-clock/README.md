# Can we tell when and from which direction another pulse will arrive?

[T-5045](../../theories/failed/first-front-clock.md) · [#5045](https://github.com/DenisSergeevitch/whales2human/pull/5045) · 29 December 2026 UTC · @wargoblin with OpenAI Codex

**The two-date test failed.** In 90 seconds on 29 December, a forecast
made from one arrival matched a later arrival in time and direction
17 times out of 88. A constant delay learned on other dates gave 7
hits. Choosing a separate constant for each buoy after seeing the
evaluation outcomes gave 21. On 1 January just one forecast qualified.

[Decision rule and timing](plan.md) · [Additional comparisons](audit-plan.md) ·
[Date totals](results/original-replayed.tsv) · [Per-buoy counts](results/attrition.tsv)

## From a pressure peak to a forecast

Each buoy has four hydrophones. For a distant source below an upright
array, a flat surface should reverse the vertical component of the
arrival direction. The difference in arrival time between the top
and the three base hydrophones estimates that component. Scale it by
twice the receiver depth divided by the array height to predict a
delay. Reverse the vertical component to predict the pattern of
relative times on the four hydrophones.

This follows [@khakhulin's first-arrival forecast, #85](../pulse-path.md#predicting-before-any-repeat).
That study searched 2–6.5 ms for copies with reversed pressure.
Here the delay range is 6–30 ms. The later sound must independently
pass a four-channel check. Its shape and sign can differ from the
trigger. We ask about joint timing and direction. In [#5043](https://github.com/DenisSergeevitch/whales2human/pull/5043)
both arrivals had already been picked when testing a path assignment.

The detector uses Tetra-A as reference. Four-waveform alignment can
use samples through 102 ticks (1.02 ms) after the reference peak.
The centered FIR costs 40 ticks of lookahead, the largest lag 37
and the window radius 25. The peak and noise tests use earlier
cutoffs. A candidate target must use only samples after that point.
At 100 kHz require its time within ±75 ticks (0.75 ms) and its
direction within 10°. Any qualifying target scores once per forecast.
The rule defines an information cutoff. We measured no live processing
latency. See [the full method](plan.md#issue-and-assess).

## Primary comparison

Each evaluation date must supply 40 forecasts and at least two buoys
with ten each. On **each** date we require ≥15% joint hits, ≥10
percentage points above mean flanks, ≥5 points above the best constant
per buoy fitted on that date, more hits than keeping the direction,
and positive flank gain after removing any one buoy. All rules refer
to the same issues. The shifted windows are 2.5 ms either side.

| Date | Role | Issues | Joint | Earlier / later | Keep direction | Best fitted constant |
|---|---|---:|---:|---:|---:|---:|
| 28 Dec 2023 | Development | 1 | 0 | 0 / 0 | 0 | 0 |
| 15 Dec 2023 | Development | 931 | 102 | 34 / 32 | 74 | 97 |
| 11 Jan 2024 | Development | 703 | 75 | 9 / 18 | 17 | 76 |
| 29 Dec 2023 | Evaluation | 88 | 17 | 3 / 3 | 10 | 21 |
| 1 Jan 2024 | Evaluation | 1 | 0 | 0 / 0 | 0 | 0 |

December 29 clears the coverage minimum. Its 17 hits (19.32%) beat
the mean flanks by 15.91 points, at least 11.25 after any one buoy
is removed. It loses to the fitted delay by 4.55 points. There were
25 time hits before the angle requirement. Swapping the depth between
paired buoys leaves only 49 comparable forecasts and gives 0 joint
hits against 3 on the original depths. On this date no joint hit
reuses another hit's target on the same buoy. Overlapping search
windows, different views of the same event, other trains and common
environmental conditions still prevent treating the 88 issues as
independent trials.

**Why so few on 1 January?** Of 2,544 triggers, 1,143 passed the local
four-channel check. The estimated delay was negative for 371 and
between zero and 6 ms for 771. Only one entered the allowed range.
On December 29 the corresponding counts are 2,830, 1,851, 650 and
1,113, leaving 88. No issued forecast on any date lacked the required
future. This limits coverage even in active recordings.

## What changes with the comparison?

The fitted constant deliberately has access to outcomes from the
same buoy and date. It is an upper benchmark among single integer
delays for that buoy, unavailable to a forecaster at the time.
Conversely the extra [development constants](results/held-baselines.tsv)
use only other dates, pooling their scores per buoy. These dates
include 11 January, which comes **after** both evaluation dates.
The split tests transfer across recordings. It cannot demonstrate
calendar-forward deployment. All timing rivals keep the same predicted
direction and issues within a row.

| 29 December rule | Issues | Mirror | Other dates | With feedback | Same-date fit |
|---|---:|---:|---:|---:|---:|
| Any qualifying target | 88 | 17 | 7 | 6 | 21 |
| Only first eligible target | 88 | 7 | 3 | 3 | 10 |
| Non-overlapping windows | 64 | 13 | 6 | 5 | 19 |
| No qualifying peak in preceding 30 ms | 38 | 7 | 2 | 1 | 8 |

[All rows, including development](results/diagnostics.tsv). Feedback
adds only earlier outcomes whose measurement has finished. The four
development constants A–D were 18.53, 10.23, 9.28 and 12.53 ms.
A fixed 18 ms gave no evaluation hits. The primary hits by buoy
on December 29 were 0/1, 9/33, 5/8 and 3/46. The five hits at C
come from fewer than ten forecasts. The diagnostics also include
cyclic shifts, and allow a continuous delay instead of integer ticks
for the fitted constant. None changes the primary rule or verdict.

A trigger might already be a later component of a click. A target
could be an echo, a second emission, noise or another train.
The 17 hits do not establish which path or animal produced the sound.
In particular, restricting the score to the first eligible target
loses ten hits. There is no source, recipient or behavior assignment.

## Source and overlap

Jörg Rychen and colleagues, ETH Zürich,
[WhaleSonic, hydrophone array recordings of cetaceans in northern Norway, 2023–2024](https://doi.org/10.3929/ethz-b-000722140)
(2026), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
[Full credits and prior uses](../../SOURCES.md#s09-whalesonic) ·
[Release guide](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/WhaleSonic_Data_README.md).
The [equipment description](https://doi.org/10.64898/2026.11.02.763576),
p. 8 and Fig. 3b, gives 38.5 cm between the inward-facing elements.
The 50 cm dimension describes the frame. The forecast assumes an
upright regular tetrahedron and nominal depths. The orientation during
each pulse is unknown. All filtering, measurements and analysis here
are ours. No sound or position tracks included.

The public [plan](plan.md) collects prior local work **after** scoring.
The procedure preceded the local results. Some evaluation arrays were
already present. The [#85 manifest](../pulse_path.sha256) includes B
and D for the same two evaluation files. The [#1444 plan](../s09-buzz-approach-plan.md)
uses Top at all four buoys, with the January file in development.
See also [#1624](https://github.com/DenisSergeevitch/whales2human/pull/1624)
on December 29. This is exploratory reanalysis. The date labels apply
to the split within this study only.

## Replay

From this directory use `python3 -IB recount.py` for the decision rules
and arithmetic on the public counts, no external packages or sound.
The two evaluation labels should read `fail` and `few`.

For the audio replay obtain the original HDF5 files from the
[ETH release](https://doi.org/10.3929/ethz-b-000722140). Keep them in
a local folder outside the repository. Read from sample zero on
Tetra-A, B, C and Top at each of Rec-A through Rec-D.

| File from the Recordings directory | Code | Seconds |
|---|---|---:|
| `2023-12-28--17-08-10--01-16-10.hdf5` | D28 | 240 |
| `2023-12-15--21-24-43--00-50-34.hdf5` | D15 | 120 |
| `2024-01-11--08-00-48--04-35-27.hdf5` | J11 | 120 |
| `2023-12-29--17-12-53--01-55-12.hdf5` | D29 | 90 |
| `2024-01-01--17-01-42--00-25-39.hdf5` | J01 | 90 |

[Extraction](extract.py) writes a **new** local folder with about 4.2 GB
of arrays. The [hashes](samples.sha256) cover little-endian float32 Pa
samples in order, excluding NPY headers. The code checks every channel.
For large files, the same time slices can be read via HDF5 range access.
Use h5py 3.16.0 to read HDF5. The scoring environment used Python
3.12.16, NumPy 2.3.5 and SciPy 1.18.1. Byte comparisons can depend on
versions and platform.

```sh
python3 -IB extract.py /data/recordings /data/new-arrays
sh replay.sh /data/new-arrays
```

[Replay script](replay.sh) runs the [forecaster](first.py) and
[separate implementation](check.py). The latter uses chunked filtering,
explicit peak comparisons and independent waveform matching. It compares
115,587 fields in the forecast outputs, with 2 × 10⁻⁸ absolute tolerance
on numbers. Both implementations check selected forecasts with later
samples cut off. It then writes the additional checks locally and
compares the published tables and [log](results/replay.txt) byte for
byte. Empty diagnostic cells or NA mark unavailable comparisons.
Expected final line is `Five dates, 20 buoy recordings, all published checks matched.`
