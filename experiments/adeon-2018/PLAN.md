# Plan. Do neighbours still forecast a whale's next two minutes in recordings nobody has opened?

Written on 2026-12-22, before any audio from a flagged hour of the test landers was opened. Owner @palsol, with a Claude Code agent (Claude Opus 5.6).
Track ID to follow the pull request number. Parent: [#1254](https://github.com/DenisSergeevitch/whales2human/pull/1254) by @abarsegov, still open. This is an independent check, not part of that study.

## Question

#1254 reports that whales which click at the same time swim the same way, and that the movement of the others improves a two-minute forecast of a whale's movement.
Its author froze a second question that got no data: **do the present neighbours still help once the earlier course of the group is known?** This plan asks both on a new season.

The acoustic input is the bearing of ordinary clicks. The caller is any other whale in the recording. The recipient is the whale being forecast. The outcome is its sideways speed over the next 120 s.

**Strongest rival.** The group shares a course that changes slowly, and nobody reacts to anybody. The earlier course is only a noisy measure of it, so present neighbours could add
information without any reaction. Part C puts a number on that.

## Recordings

[ADEON](https://doi.org/10.25921/0ysj-0c90) bottom landers of June to November 2018: BLE AMAR508, WIL AMAR379, SAV AMAR505. The ledger lists the 2018-11 to 2020 landers as read. I found no mention of these three.
They record 19 of every 20 minutes at 8 kHz, one file per hydrophone. Hours come from the published [presence tables](https://doi.org/10.6084/m9.figshare.16595684) (`ValidatedSpermWhale` or `AutomatedSpermWhale` = 1),
which say nothing about movement. [Every recording in the test](recordings.csv): 567 at BLE, 117 at WIL, 45 at SAV.
5 and 6 November 2018 are left out, because the next lander starts on 6 November and may hold the same whales. HAT and JAX are left out, because their automatic labels have a stated precision of 0.13 to 0.15.

A deployment enters if at least 90% of loud clicks lie on the calibration ellipsoid, the median echo-delay error is below 40 ms, and the two estimates of the vertical agree within 20 degrees.
The first two rules are those of #1254. The third is new, because CHB passed there with a disagreement of 90 degrees.

## Method

[`early.py`](early.py) reads the audio with the click tracker of #1254 at commit `3bca269f`. [`score.py`](score.py) is new. It differs from #1254 on purpose:

- Speeds use 120 s, not 30 s. At 8 kHz a bearing is about three times noisier.
- Predictors use bearings of clicks before the forecast only, and the outcome uses the range known at that moment. The assignment of clicks to whales still uses the whole recording.
- No fitted coefficients. The score is a partial correlation, so nothing is carried over from another lander.

The recipient's own movement is its last 120 s and the 120 s before that. The earlier course comes from all whales 20 to 90 minutes before. #1254 used recordings up to 1.5 h before.

## Decision

Entering deployments pooled. Intervals are 95% and resample station-days.

| Part | Prediction | It fails if |
| --- | --- | --- |
| A. Neighbours, given the whale's own movement | above 0 | the interval includes 0. No verdict below 300 forecasts or 15 station-days |
| B. Neighbours, given own movement and the earlier course | above 0 | the interval includes 0. No verdict below 100 forecasts or 10 station-days |
| Guard. A and B with neighbours at least 15 degrees away | above 0 | the interval includes 0. Then the part is called fragile, because one whale split into two tracks could cause it |
| C. More than a shared course | A and B exceed 97.5% of 200 simulated groups that only share a slowly changing course | they do not. Then the rival is enough |
| D. Change of the neighbours in the last two minutes (exploratory) | none expected | |

The simulation keeps every whale, time and bearing. Its variances come from the same test recordings.
Each site and the result without the heaviest station-day are reported whatever they show. No part can show that a whale listened. A passed part C would still allow something they all meet at once, such as prey.

## Already seen

- The results, code and pages of #1254 to #1257.
- Development on spent recordings only: 63 random flagged hours of BLE AMAR384 (2018-2019), 189 recordings. Audio reduced to 8 kHz was compared with the original.
  I tried bands from 0.8, 1.2, 1.6 and 2.0 kHz up to 3.8 kHz and windows of 30, 60, 120 and 240 s, on 28 recordings with many clicks.
  Correlation of sideways speed between the two versions: 0.51 at 30 s, 0.76 at 60 s, 0.89 at 120 s, with 1.6 to 3.8 kHz. I chose 120 s for that reason. About half of the two-minute speeds are lost at 8 kHz.
- The new score on that sample at 16 kHz: 27 forecasts, A -0.023 (-0.649 to 0.492), B +0.144 (-0.636 to 0.495). This is too little to say anything.
- From the test landers: file lists, headers, the presence tables, and two recordings of 1 July 2018 outside the flagged hours, to check the reader. They gave 13 and 0 clicks.

## Limits known in advance

The author of #1254 used the same site in later years, so this is another season and not another population. Whales in different recordings may be the same animals.
The tracker was developed on 5-minute recordings and is used here on 19-minute ones. I will report the number of tracks before the scores.

## Outcome, 2026-12-22

Added after the score. Everything above is as frozen in commit 694131c3.

| Deployment | On the ellipsoid | Echo-delay error | Vertical estimates differ by | Recordings with whales, trains | Enters |
| --- | --- | --- | --- | --- | --- |
| BLE AMAR508 | 97.1% | 25 ms | 2.2 degrees | 282, 2,466 | yes |
| WIL AMAR379 | 94.7% | 25 ms | 0.9 degrees | 42, 136 | yes, but no forecast |
| SAV AMAR505 | 88.4% | 99 ms | 18.0 degrees | 2, 16 | no |

A and B: no verdict, 7 and 6 station-days. C: not passed. [Result and weak points](../../theories/current/adeon-2018-neighbours.md).

Changes after the freeze: `check.py` was added before any test track existed. The number of workers became a setting. `breakdown.py` was written after the score and changes no result.
