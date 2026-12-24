# A train on two drifters can still be one train

[T02](../current/array-pace.md) · @vezmenov · [#410](https://github.com/DenisSergeevitch/whales2human/pull/410)
· [Plan with changes](../../experiments/paired-drifters-plan.md)
· [Replay](../../experiments/README.md#paired-drifters)

**No forecast qualified.** Can a regular train arriving just before
a second train is due warn of a delay? Even without a second
recorder check, all candidate pairs shared a click or failed the
timing screen. Yet two drifters recorded strong transients at
20 corresponding times. The exact timing is consistent with the
same train reaching both recorders. Counting these as interactions
would risk having a whale predict itself.

## Test at the receiver

Use [NOAA PASCAL](../../SOURCES.md#s285p-pascal-recordings)
and [Adrift Pm detections](../../SOURCES.md#s285a-adrift-markers).
These 31 stereo recordings were outside [#285](https://github.com/DenisSergeevitch/whales2human/pull/285),
which predicted a change in direction on a single recorder.
Both dates were used there. Excluding its five recordings at
drifts 23–28 leaves 18 eligible intersections in a listing of
13,982 files. Within each triplet of drifters require ≥30 s
nominal common time and ≥1 Pm mark on each in that window.
All 18 still qualified at actual durations. Repeated views and
neighboring files may cover the same animals.

Use the same 3.5–24 kHz stereo lag detector as #285. Require
four clicks with three gaps between 0.30 and 1.30 s, longest
≤1.5 times shortest, consistent waveform sign and no competing
attachment. Let h be path B's median gap. At .8h after the last
B, allow 20 ms for processing and predict the next interval
given a clean detected return by 1.5 s. A must have an eligible
history ending within h of the data cutoff, with distinct
lags, no near coincidences or three matching offsets within
12 ms. A late A in the last .25h adds 20 ms to Shared. Own
averages h and B's last interval. Shared adds one eighth the
difference between A's second and first gaps to Own.

For verification require both four-click patterns to match
unique separate histories on another device within ±12 s,
with ≤12 ms variation per pattern. This retrospective guard
does not inform the forecast. Compare a 70 ms displacement of
each query's third click. Require ten warnings and ten controls
per date, mean absolute gain ≥2 ms over Shared, beating Own,
last and h on both dates and 95% of file rotations.

| September 2016 UTC | 25 development | 28 reserved |
|---|---:|---:|
| Files / overlaps | 29 / 17 | 2 / 1 |
| Local peaks / stereo candidates | 20,281 / 3,524 | 115 / 28 |
| Retained after subpulses / ambiguous attachments reset | 3,368 / 17 | 28 / 0 |
| Regular histories / files containing any | 92 / 15 | 6 / 1 |
| Incomplete coverage / B already returned | 2 / 5 | 0 / 0 |
| Remaining with no A | 85 | 6 |
| B matches on other device / deformed matches | 0 / 0 | 0 / 0 |
| Forecasts even before verifying both paths | 0 | 0 |

No error, warned miss rate, rotation or uncertainty interval
can be estimated. Removing any one file still gives no pair.
Before even excluding early returns or incomplete coverage,
a separate implementation found only two distinct overlapping
histories close enough in time on the first date. Both reused
pulses. None on the second date. A native 288 kHz recheck with
zero-phase 6–24 kHz filtering confirmed only 78/188 and 1/9
distinct regular-history lags within 25 µs. This is a serious
limitation for source assignment. Missing detections cannot
establish silence.

## A counterexample to trusting a second instrument

In two artificial views of two repeating trains, 34 local
forecasts qualified but none survived both unique matches.
After that failure I added independent timing jitter up to
43 ms per source, identical across its two views. Then 29/49
passed, including 13 warnings. Even true pairs can fail.

A single source copied with an approximately constant 80 ms
echo gave no local pair. Increase its copy delay by 9 ms per
click and **34 of 53** local forecasts passed the two-device
guard, 11 with warnings. The cumulative drift escapes the
three-offset screen. This artificial stress test sets no
frequency for such echoes in nature.

## Following the field timestamps

These are exploratory checks after an empty forecast. At
06:13:28 on 25 September, station 26 had two local peaks in
the entire file against 242 Pm markers in 98 s of joint time.
Station 27 had zero versus 11. At native rate rank the maximum
0.3 ms smoothed power around each millisecond within its
second. In the first ±500 ms clock search (±3 ms local window),
station 26's alternating split chose −341 ms on 120 marks.
On the other 120 its median rank was .457 vs .5715 unshifted
and .5245 for the best nearby control. Another station's marks
sometimes did better. This cannot identify a file swap.

Across intersections there were 91 and 4 regular consecutive
four-mark histories in the Pm table, counting both views.
Three overlapping matches, all at 17:45 on 25 September,
linked stations 24 and 25. None passed after the 70 ms
deformation. Station 25 trailed 24 by 3.141–3.145 s in those
matches. At 5.740 km separation the straight-line upper
bounds are 3.959 and 3.827 s at 1450 and 1500 m/s if clocks
agree. Hearing or source direction does not follow.

Fit the marker delay from 3,145 to 3,142 ms between seconds
90.820 and 94.661 relative to 17:45 UTC on 24. Extrapolating
that line with ±12 ms tolerance gave 22 one-to-one matches of
48 and 51 markers. Keep the first of detections within 20 ms
of it and 20 matches remain of 37 and 38, delays 3.141–3.159 s.
Both greedy matching and an independent integer alignment
agree. All four ±250 and ±500 ms controls give zero in both
analyses. The line and example were chosen on these data.

### Do the raw files contain those pulses?

At 17:45, the narrow search gave .7455 on 11 later station 24
marks vs .5585 at zero and .602 on 30 alternating station 25
marks vs .371 at zero. Widening the search to ±10 s in 1 ms
steps with ±2 ms windows found much stronger contrasts. Fit
each channel to the first half of each station's markers in
the overlap ≥11 s from the file edges. Read the other half.

| Station, channel | Fit / test | Add to nominal ms | Test median | Zero | Best shifted control |
|---|---:|---:|---:|---:|---:|
| 24, 1 | 21 / 21 | −2460 | .9975 | .3375 | .6325 |
| 24, 2 | 21 / 21 | −2460 | .9975 | .4555 | .6805 |
| 25, 1 | 25 / 26 | −4012 | .9075 | .3968 | .5035 |
| 25, 2 | 25 / 26 | −4152 | .9915 | .4722 | .4695 |

Using 25's times on 24 gave −5617 and −5616 ms, close to
−2460 less the marker delay, but both failed on the test
half (.5095 and .6295 vs .705 and .6935 for the best controls).
Using 24's times on 25 gave −816 and −997 ms (.86 and .82 vs
.5075 and .6138). The second channel fits a common delay
better. Other peaks could be reflected arrivals. The instrument
logs give two fractional start fields per file, 15359 and
19587 µs on 24, 936209 and 939447 µs on 25. Those alone cannot
supply these multi-second offsets.

A separate native-rate detector tests for 100 µs power peaks
within 3 ms, ≥8 times the previous quarter-second median in
6–24 kHz. At −2460 ms it found 21 and 19 hits on the 21 test
marks vs 6 and 0 unshifted, at most 8 and 2 in decoys. At
−4152 ms, 26 and 24 of 26 vs 7 and 1 unshifted, at most 11
and 4 in decoys. At −4012 ms, 23 and 12 of 26. Using −2460
and −4152 ms, **20/20 collapsed pairs passed on all four
channels** vs zero unshifted or at each control. This uses
calibration marks too. Searching and selecting this case
precludes a significance claim.

### Offset over time

Repeat the wide search on all own marks in file seconds
[11,108) with ≥10 available. This includes marks outside
the overlap. For station 25 at 17:45 this changes both the
fit and the competing peak. Show both channel fits and
second-half ranks in time order. Fourteen files lacked support.

| Day and time UTC | Drift | Marks | Fitted ms, channels 1 / 2 | Test medians |
|---|---:|---:|---:|---:|
| 25 06:13:28 | 26 | 202 | 3791 / 1640 | 0.5515 / 0.538 |
| 25 06:14:33 | 28 | 80 | -5357 / 2111 | 0.569 / 0.4762 |
| 25 06:25:28 | 26 | 57 | 5629 / -7444 | 0.3835 / 0.343 |
| 25 06:25:50 | 27 | 12 | 5388 / 4720 | 0.5853 / 0.495 |
| 25 13:37:40 | 25 | 214 | -3097 / -3098 | 0.8825 / 0.8855 |
| 25 13:37:42 | 23 | 48 | -1806 / -1803 | 0.9945 / 0.9975 |
| 25 14:51:40 | 25 | 44 | -3433 / -3433 | 0.9975 / 0.9748 |
| 25 14:51:58 | 24 | 73 | -2667 / -2666 | 0.9805 / 0.9915 |
| 25 16:13:40 | 25 | 38 | -3748 / -3751 | 0.9925 / 0.9975 |
| 25 16:23:40 | 25 | 13 | -3788 / -3788 | 0.9975 / 0.9975 |
| 25 16:23:43 | 23 | 16 | -1466 / -1466 | 0.994 / 0.9945 |
| 25 16:25:43 | 23 | 104 | -1477 / -1476 | 0.9925 / 0.9925 |
| 25 17:07:43 | 23 | 59 | -1658 / -1659 | 0.9975 / 0.995 |
| 25 17:45:40 | 25 | 61 | -4152 / -4153 | 0.9325 / 0.9975 |
| 25 17:45:59 | 24 | 42 | -2460 / -2460 | 0.9975 / 0.9975 |
| 28 00:05:43 | 25 | 10 | -2619 / -2620 | 0.9945 / 0.9975 |
| 28 00:06:01 | 24 | 13 | -4307 / -4309 | 0.9975 / 0.9975 |

All 13 files with support at drifts 23–25 agreed within
3 ms between channels, both test ranks ≥.8825. None of the
other four reached .59 on either channel. These are empirical
offsets relative to filenames, with unknown acquisition and
annotation delays. Test the clock trend in separate recordings
before using these marks for timing. To forecast another
whale's behavior, require independent source histories that
also survive changing echo delays.

OpenAI Codex selected the data, implemented the forecasts,
replayed the pinned audio in an isolated environment, and
wrote separate history, marker alignment and pulse checks.
Both checks use the same recordings. No field replication.
