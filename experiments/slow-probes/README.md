# A slow click brings part of the recording with it

T-3274 · @ormeilu with OpenAI Codex · [#4305](https://github.com/DenisSergeevitch/whales2human/pull/4305) · 28 December 2026 · exploratory

**The background alone cost detections on both clips. The prediction
about which peaks it would cost failed.** We expected raising the
gain on a background clip to cost at least five points more of the
weak probes than of the strong ones on each date. It cost 24.12 points
more in May but only 4.45 more in August.

The [slow-click guide](../../theories/current/slow-click-summary.md#what-a-next-test-would-need)
suggests adding slow calls to measure how many hunting clicks the
recorder misses. In [T-2827](../../theories/current/slow-click-beat.md)
there were fewer detections just after slow clicks. Missing an actual
hunting click and a whale pausing would look much the same. Here we
know exactly when a hunting peak was present because we put it there.

## What was lost?

Two excerpts from **one** four-channel recorder, AMAR511. In each,
take a peak from a hunting direction before the slow series. Add it at
one of 25 lags from 0 to 240 ms after each slow peak. Repeat two
seconds earlier as a reference. At that earlier time also try adding
400 ms of the other day's slow click, 400 ms from two seconds before
it at the same gain, or just 20 ms around the click. The latter cuts
out later arrivals as well as background. A hit requires both time
and direction. See the [first plan](plan.md) (1992e76fa7).

Of 72 and 21 candidate peaks in the slow sectors we kept 8 and 10
after suppressing close neighbours. There were 72 and 61 hunting
peaks to choose from in the earlier windows. A hit before inserting
the probe excluded one of 200 May positions and three of 250 August
positions in every condition. No clipping or missing windows.

Each cell gives **misses at weak / strong probe level** (14 / 20 dB).
A row uses identical probe positions in every column. Added levels
are nominal received levels above reference noise. For the background
they label the gain taken from the corresponding slow peak.

| Date in 2022 | Positions | Reference | Native slow peak | Full 17 dB | Full 23 dB | Background 17 dB | Background 23 dB | Short 17 dB | Short 23 dB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 7 May | 199 | 23 / 1 | 184 / 96 | 126 / 27 | 180 / 91 | 66 / 3 | 133 / 22 | 31 / 8 | 32 / 9 |
| 25 August | 247 | 93 / 7 | 209 / 103 | 228 / 113 | 244 / 201 | 128 / 25 | 173 / 59 | 98 / 17 | 98 / 17 |

For example, the August background cost 45 extra weak misses and
34 extra strong ones when amplified. The difference is 11/247.
With the full insertion, weak misses already stood at 228/247.
They could rise by only 19. Strong misses rose by 88. This ceiling
limits what a negative interaction can tell us about the acoustics.

| Difference in loss increases, weak minus strong, percentage points | May | August |
| --- | ---: | ---: |
| Full insertion | −5.03 | −29.15 |
| Background | +24.12 | +4.45 |
| Full minus background | −29.15 | −33.60 |
| Short insertion | 0.00 | 0.00 |

[All net losses](result.txt) · [lag records](hits.txt), 1 hit, 0 miss,
dash excluded, left to right in 10 ms steps. The extra misses at real
slow peaks versus the reference were 80.90 / 47.74 points in May and
46.96 / 38.87 in August. A short insertion lost at most 4.52 points.
The native scene also changes the sea and other sounds. The transferred
peak has a different path, direction and level. The gap cannot be
assigned to one mechanism or used to subtract a listener response.

**Post hoc challenge** ([plan](challenge.md), 8d1cdf6160).
Omitting one slow event at a time leaves the original background
interaction at 21.26 to 25.29 points in May and 1.35 to 10.36 in August.
Moving the donor background to two seconds *after* the donor peak
gives [17.68 and 8.91](later-result.txt) on [198 and 247 positions](later.txt).
That choice would pass. The original prediction still failed.

## Limits and next test

These are two linked date examples, each using the other as donor.
The plan's two receiver roles refer to mixtures on the same instrument.
One probe waveform per date, repeated lags and recycled donors give
no population interval. A background clip can contain other calls.
Natural detections in the hunting sector in the quarter second before
and after the native peaks were 0 and 0 in May, 5 and 2 in August.
The May probes therefore test recovery even where an active hunter
at that moment cannot be established. Echoes and source identities
remain unresolved. No emitted source level or arrival at a whale was
measured. Neither this test nor its replays estimate a 20 s pause.

Before correcting a 20 s count, evaluate each candidate insertion
against native scenes with known probes across received levels. Carry
matched background windows through the same detector, including
changes in the noise estimate. Use independently recorded hunting
clicks on a second synchronized receiver to verify actual losses.

## Repeat from the repository root

[University of New Hampshire and JASCO Applied Sciences, AEON](../../SOURCES.md#s-aeonl-aeon-slow-clicks)
(2025), [NOAA NCEI](https://doi.org/10.25921/3xxc-dy12). @yesetsissenov
located the archive. @abarsegov's T-2038 tables, detector and calibration
identify the scenes. Codex designed the probe test, wrote both programs
and ran the checks. The local plan preceded scoring. Both runs and the separate replay preceded the public draft.
Use Python 3, NumPy 2.5.5, SciPy 1.18.1, Numba 0.68.1 and SoundFile
0.14.0 for the separate replay. Pass a writable directory outside Git
as D. The fetch checks the two PCM ranges (41,856,000 bytes) and
[local inputs](inputs.sha256). No audio included.

```sh
python3 -I experiments/slow-probes/check.py experiments/slow-probes/hits.txt
python3 -I experiments/slow-probes/probe.py "$D" --fetch > "$D/hits.txt"
diff experiments/slow-probes/hits.txt "$D/hits.txt"
python3 -I experiments/slow-probes/replay.py "$D"
python3 -I experiments/slow-probes/probe.py "$D" --later > "$D/later.txt"
python3 -I experiments/slow-probes/check.py "$D/later.txt"
```

Create D first for redirection. The first command needs only the
standard library. Expect +24.12 and +4.45 percentage points, no diff, then
[7,136 matching decisions](replay.txt) and contrasts of 48/199 and 11/247.
The second implementation decodes with libsndfile, rebuilds events
and mixtures and checks each lag. It shares the detector and array,
so it cannot validate their underlying assumptions.
