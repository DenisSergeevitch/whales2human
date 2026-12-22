# Does a higher spectral centroid precede a longer gap?

**Retire the robust positive prediction.** On both May dates the adjusted
slope exceeded the rotated comparison, but removing one clip could
reverse it. A stricter noise screen also reversed the 23 May result.
These are exploratory associations on two previously studied dates.

The [plan](click-accent-plan.md) at `20872471` tests the continuous
power centroid at every interior position. Related questions include
[second-click band and shorter gaps](https://github.com/DenisSergeevitch/whales2human/pull/633),
[locating spectral change](https://github.com/DenisSergeevitch/whales2human/pull/692)
and [receiver bias](https://github.com/DenisSergeevitch/whales2human/pull/1043).

## Replay

Use [Gubnitsky et al., S04](../SOURCES.md#s04-may-recordings), first
worksheets and corresponding mono 60 kHz FLACs in `$D/S04`. The
[script](click_accent.py) checks [worksheet](inputs.sha256) and
[audio](may-audio.sha256) hashes. Use sw140a 2, 3, 15, 16, sw140b
11–14, 25 and sw143a 1–7, 9. I overlooked sw143a 6 in the initial
inventory. The supplemental plan at `9e1bf943` adds it separately.
Ten other launch clips lacked local audio. Overlapping b19/21/26
views stay excluded. No equal-length sequence matched across recorders
on every gap within 2 ms using rounded sample times.

```sh
# Python 3.11.6 in a virtual environment
python3 -m pip install numpy==2.3.5 soundfile==0.13.1 xlrd==2.0.2
python3 -IB experiments/click_accent.py "$D"
```

All 390 primary worksheet rows passed ordering, count and binary flag
checks. Each first click lacks prior timing and each final click lacks
a within-row successor. Count the first failed screen on the preceding
click, then the current one. Sparse cells have fewer than three survivors.

| May 2018 | Rows | Marks | Interior | Crowded | Clipped | Weak | Sparse | Used clicks / rows / cells / clips |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 20 | 259 | 1449 | 931 | 83 | 198 | 332 | 27 | 291 / 118 / 44 / 9 |
| 23 | 131 | 747 | 485 | 50 | 254 | 35 | 46 | 100 / 45 / 19 / 4 |

There were no edge losses. Audio features end by +4 ms. Isolation
within ±20 ms uses later annotations and excludes all 9 and 44 next
gaps at most 20 ms respectively, including cases already excluded
by another screen. This retrospective selection and the requirement
of a marked successor preclude an online forecast.

## Adjusted gap change in ms per kHz

Within each date, subtract clip × focal flag × position means and
remove linear effects of the last and mean preceding gaps, preceding
centroid and both clicks' log peaks and log background RMS. Regress
the remaining gap on remaining centroid, weighting each click equally.
Rotate only current centroid one step forward in mark order within
each cell and refit. This preserves the local distribution but can
retain slow drift. Each entry gives observed / rotated slopes.

| May | 3 ms | 1.5 ms | 5 ms | 3 ms, peak/RMS ≥12 instead of ≥8 |
|---|---:|---:|---:|---:|
| 20 | 1.799 / 1.470 | 2.174 / 1.457 | 2.094 / 1.503 | 13.594 / 1.934 (179 clicks) |
| 23 | 1.056 / −0.041 | 0.795 / 0.092 | 1.955 / −0.110 | −3.379 / 0.479 (66 clicks) |
| 23 including clip 6 (113 clicks) | 1.324 / −0.079 | 0.961 / 0.044 | 2.139 / −0.142 | −0.311 / −0.063 (79 clicks) |

Primary deletion ranges were −0.397 to 5.497 on 20 May and −0.442
to 6.329 on 23 May. Dropping b11 and a5 respectively gave the minima.
Dropping the largest clips (b25, 68 clicks and a7, 61 clicks) gave
4.293 and 6.329. Clips may share encounters. Two dates cannot
establish population uncertainty.

Adjusted centroid and gap had opposite signs on 134/291 and 50/100
clicks. At sw140a_Coda_15 row 15 click 2 the centroid was 0.346 kHz
above expectation and the gap 46.82 ms shorter. At sw143a_Coda_7
row 55 click 5 the deviations were +0.407 kHz and −14.33 ms.
Direct worksheet subtraction gave 142.137 and 98.200 ms, consistent
with 142.133 and 98.200 after rounding marks to audio samples.
A second fit using explicit cell indicators on uncentered data checked
all full-sample slopes on the same extracted features.

The focal flag is a local proxy. Other callers can share a flag.
An isolated peak may still be a reflection, and changes in beam or
travel time can affect the received spectrum or interval. Test new
dates with simultaneous unclipped receivers, independent caller and
direct-path assignments and a quality screen frozen before the next
click. No recipient behavior or meaning was measured.
