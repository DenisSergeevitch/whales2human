# Every largest disjoint set favors click spectra over earlier sound

The [original 28 pairs](id-bandstereo.md) came from duration-first
selection before background screening. After screening, **41 pairs**
can coexist without reusing a possible crop component. Across all
86,190,943,708,800 such selections the episode-balanced advantage
over earlier sound is at least **10.51 percentage points**. Removing
any one episode leaves at least **5.53 points**. These rounded bounds
concern one March 2, 2015 recording. They describe sensitivity to
pair selection, without assuming independent trials.

| Panel | Greedy → maximum | Maximum sets | Spectrum accuracy | Minus earlier | Minus level | Minus profile |
|---|---:|---:|---:|---:|---:|---:|
| 231 matched |28 → 41|86,190,943,708,800|75.56–95.48%|+10.51 to +42.07|−14.56 to +18.13|−17.66 to +6.01|
| 68 with 3 dB restriction |11 → 27|2,592|78.01–85.72%|+11.91 to +28.02|−4.29 to +20.65|−12.61 to −2.88|

Differences in percentage points use **the same pairs for each
comparison**. The extreme selections can differ between columns.
The level comparison can reverse in both panels. The autocorrelation
profile beats spectrum on every maximum restricted set across six
episodes. Omitting 1206 permits spectrum to lead by 0.83 points.

## Episodes and omissions

Each range gives the paired spectrum advantage over earlier sound
in points. The last two columns give the minimum on the other five
episodes when the named episode is removed.

| Episode | Matched pairs | Matched range | Restricted pairs | Restricted range | Omitted, matched | Omitted, restricted |
|---|---:|---:|---:|---:|---:|---:|
|1206|10|+6.25 to +56.25|7|+3.57 to +21.43|+11.36|+13.58|
|1258|5|0 to +37.50|5|−13.33 to +21.67|+12.61|+16.96|
|1291|7|−8.93 to +53.57|6|+20.83 to +45.83|+14.40|+10.13|
|1336|5|+10.00 to +27.50|4|+31.25 to +37.50|+10.61|+8.05|
|1359|6|+35.42 to +47.92|2|+37.50 to +50.00|+5.53|+6.80|
|1392|8|+20.31 to +29.69|3|−8.33 only|+8.55|+15.96|

After any one omission, minimum spectrum accuracy is 71.92% on
matched and 73.61% on restricted sets. Both pass the [planned](id-bandstereo-bounds-plan.md)
checks against chance and earlier sound. Individual episodes permit
reversals. The restricted maximum includes episode 1392, absent from
the original restricted greedy set.

## Verification

The [code](id_bandstereo_bounds.py) uses frozen [pair scores](id-bandstereo-pairs.csv)
and [crop membership](id-audiopauses-members.csv). For each remaining
component, a matching either leaves it unused or includes exactly one
incident clip pair. These disjoint branches count each maximum set
once. A second enumeration by increasing edge index verifies counts.
Independent binary optimization at zero MIP gap agrees on every
maximum size and both endpoints of all seven metrics in each episode.

Components never cross episode boundaries. Thus maximum sizes add,
counts multiply and each equal-episode extremum is attainable by
combining its [episode witnesses](id-bandstereo-witnesses.csv).
[Exact fractions and omissions](id-bandstereo-bounds.csv) preserve
the direction averages within each pair. The restricted panel uses
only directions passing the original 3 dB check on both cuts.

Replay with Python 3.11.6, NumPy 2.4.6 and SciPy 1.17.1 from the
repository root. No audio files required.

```sh
python3 -IB experiments/id_bandstereo_bounds.py
```

Exploratory T-2535 audit by @alitsvin with Codex. [Original credits and
inputs](id-bandstereo.md#replay) cover S01, S07 and S19A. Common timing,
recording conditions and jointly selected centers remain. Matching
time separation on another deployment would test the temporal
alternative. There is no independent source attribution here.
