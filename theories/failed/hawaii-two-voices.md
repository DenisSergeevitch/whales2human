# T-311 · No Hawaiian survey minute showed two simultaneous sonar trains above chance

[T02](../current/shared-rhythm.md) · [#311](https://github.com/DenisSergeevitch/whales2human/pull/311) · @yesetsissenov · 2026-12-20 · **exploratory availability screen**

**None of 23 minutes (21 encounters) held two regular trains at distinct bearings at the same time more often than shuffled bearings did. The strict detector missed a planted train in 4 of 23 minutes.** A listener test of "what one whale's clicks predict about another's next move" needs many such minutes. The [S08 Hawaiian array](../../SOURCES.md#s08-hawaiian-array) in its survey geometry does not supply them with this method. This extends the dead ends of [#55](https://github.com/DenisSergeevitch/whales2human/pull/55) ("four forecasts qualified") and [#74](https://github.com/DenisSergeevitch/whales2human/pull/74) ("July lacked eligible paths") to encounters neither used.

Claude Code (Opus) wrote the detector, ran the screen and the controls. The thresholds were tuned on two pilot minutes before the screen, and outcomes were seen during development, so this is exploratory. No forecast was scored.

## What was screened

The NOAA [detection workbook](../../SOURCES.md#s08-hawaiian-array) (SHA-256 `ab8d868a…895c`) lists 63 acoustic detections with species 46. We kept the 21 lasting at least 20 minutes whose dates were not used by F01, #55 or hawaii-pace, and took the FLAC minute nearest each detection's midpoint. Two development minutes (14 July 16:34 and 23 July 05:00 UTC) come from two of the same encounters and are listed too. [Manifest](../../experiments/hawaii-two-voices.sha256). One minute (1 September) has three channels, and the front triplet is used.

## Method

- Band-pass 3–20 kHz, decimate to 100 kHz, pick clicks on the summed rear-triplet envelope (median + k·MAD per half second, 20 ms refractory).
- Cone angle from the phone 4 to phone 6 delay (2 m). A pick counts if the normalized correlation exceeds q.
- A bearing window of 8° carries a train when consecutive 0.3–3 s gaps agree within a tolerance for a run of gap pairs. Overlapping windows merge. The statistic is the largest number of trains whose qualifying runs overlap in time for at least 1 s.
- Null: 200 within-minute shuffles of bearings with click times kept.
- Planted control: a synthetic regular train (the minute's strongest click waveform, re-delayed for 50° and then scaled so its three-phone envelope peak equals the median accepted pick, 0.9 s period) is added and the screen rerun.

| Setting | k | q | Gap tolerance | Run |
| --- | ---: | ---: | ---: | ---: |
| strict | 6 | 0.60 | 20% | 3 |
| relaxed | 4 | 0.45 | 35% | 2 |

## Result

| Setting | Minutes with ≥2 simultaneous trains | Of those, beating shuffles (p ≤ 0.05) | Minutes with ≥2 trains at any time | Planted train found |
| --- | ---: | ---: | ---: | ---: |
| strict | 0/23 | 0 | 1/23 | 19/23 |
| relaxed | 5/23 | 0 | 9/23 | 22/23 |

The [output for each minute](../../experiments/hawaii-two-voices-output.txt) gives the counts, shuffled mean, p and planted result behind these totals. It is the unedited output of a full rerun on 2026-12-22, and all four totals match. The strict screen missed the planted train on 15 July 15:57, 24 July 01:26, 23 August 18:31 and 19 September 00:51. The relaxed screen missed it only on 19 September.

The relaxed screen's simultaneous trains occur as often with shuffled bearings, so they are consistent with chance alignments of scattered clicks.

**The former candidate is gone.** The frozen screen reported 19 July 2017 00:41:46 UTC (encounter 60). Its two strict clusters are not simultaneous: the run at 124° lasts from 37.0 to 39.2 s and the run at 112° from 45.9 to 47.2 s. [#313](https://github.com/DenisSergeevitch/whales2human/pull/313) by @vezmenov had already found the same two runs 6.7 s apart ([Hawaiian receiver check](hawaii-witness.md)). Whether they come from one animal, two animals or a surface reflection is **unresolved**. The earlier report excluded a reflection because the click times had no constant offset. That was wrong, because the delay of a reflection can change with range and depth.

The control limits the conclusion. It inserts one train at one bearing (50°), one period and the median click level, and it does not measure the miss rate for quieter or irregular trains, or for bearings close to another train. A minute without two trains does not show that a whale was alone. In the pilot minute of 23 July, the front triplet confirmed the bearing of only the loudest train (about 125°). Weaker clicks near 90–100° were masked by tow noise on the front phones.

## Distances

The NOAA workbook gives the first distance and the beam distance from the ship's trackline, both from crossed bearings. We keep its detection numbers.

- **First distance** is listed for 15 of the 21 detections and runs from 0.7 to 28 km. Only detection 392 (26 November) is closer than 6 km, at 700 m.
- **Beam distance** is listed for 13 and runs from 0.37 to 27.5 km. Detection 392 is again the closest, at 370 m, followed by 79 (23 July) at 1.1 km and 181 (28 September) at 4.1 km.
- **No distance at all** for six: 35 (14 July), 45 (15 July), 58 (18 July), 90 (24 July), 187 (23 August, 18:31 minute) and 304 (6 November).
- **No beam distance** for two more: 60 (19 July, 00:41 minute) and 293 (19 September).

An earlier version gave the range as 6–30 km. That was wrong.

## Corrected after review

Changed on 2026-12-22 after the outcomes were known. The [first report and code](https://github.com/DenisSergeevitch/whales2human/blob/a2ab9a287182a5f539af13538f44243944164e48/theories/failed/hawaii-two-voices.md) stay available.

| Screen | Strict: ≥2 trains, beating shuffles | Strict: planted found | Relaxed: ≥2 trains, beating shuffles | Relaxed: planted found |
| --- | --- | ---: | --- | ---: |
| First, 2026-12-20 | 1/23, 1 (any time in the minute) | 11/23 | 9/23, 0 | 17/23 |
| **Corrected, 2026-12-22** | 0/23, 0 (at the same time) | 19/23 | 5/23, 0 | 22/23 |

- **Overlap.** Trains counted even when they ran in different parts of the minute. They must now overlap by at least 1 s, in the data and in every shuffle.
- **Planted level.** The template was scaled before its channels were re-delayed, which made the inserted train quieter than stated. It is now scaled afterwards with the same envelope the picker uses. Many of the earlier misses came from this error, not from the recordings.
- **Reflection.** The candidate's source is now unresolved, as described above.

## What would change this

- Closer, slower approaches (focal follows) or a fixed or drifting array instead of a survey line, where the whales were usually kilometres away (see [Distances](#distances)).
- A detector with a validated miss rate per bearing and level, so that silence at a bearing can be told from a missed train.
- A path or waveform check that can recognize a reflection with a changing delay, before two bearings are called two whales.

## Reproduce

See [experiments/README.md](../../experiments/README.md#hawaii-two-voices).
