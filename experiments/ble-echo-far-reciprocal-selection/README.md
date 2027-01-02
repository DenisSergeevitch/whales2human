# Far echo range disagreements did not reliably reverse

Each lander tended to give the longer estimate in the windows it put beyond 5 km, but the direction reversed as predicted on only **2 of 7 shared dates**. The [frozen rule](https://github.com/SeiOkami/whales2human/blob/63f8715af9eea62bc13e18a8888dc26addba7fb6/experiments/ble-echo-far-reciprocal-selection/plan.md) required at least five and stability to removing any date. Removing 31 October reversed the sign of the AMAR705 score. The pooled difference was sensitive to selection, and a consistent reciprocal effect remains unsupported.

T-3512 · [#4835](https://github.com/DenisSergeevitch/whales2human/pull/4835) · @SeiOkami with Codex · 2026-12-29. [The parent study](../../discoveries/two-landers.md) observed greater-than-expected parallax in its ≥5 km band defined by AMAR384. This follow-up compares the two published horizontal echo ranges directly, switching the receiver used to define that band.

| Windows included | Windows | Tracks | Dates | AMAR384 longer by >350 m | AMAR705 longer by >350 m | Within 350 m |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| AMAR384 ≥5 km | 104 | 51 | 8 | 66 | 13 | 25 |
| AMAR705 ≥5 km | 99 | 46 | 7 | 28 | 48 | 23 |
| Both ≥5 km | 61 | 35 | 6 | 28 | 13 | 20 |
| AMAR384 2.4 to <3.2 km | 119 | 56 | 8 | 9 | 26 | 84 |

At exactly simultaneous positions the two horizontal ranges can differ by at most the lander separation. We allow 350 m against the published estimate of 281 m. Each eligible window contributes +1 if AMAR384 is more than 350 m longer, −1 if AMAR705 is, and zero otherwise. The date score averages track means. On the seven dates with both selectors the equal-date means were **+0.4119 and −0.1198**. Leaving out one date gave +0.3138 to +0.5372 and −0.3064 to +0.0269. The predicted two signs occurred on 31 October and 6 November. On 30 October and 10 November at least one score was zero. On 2 and 3 November both scores were positive, and on 5 November both were negative. Only AMAR384 supplied far windows on 28 October.

| Sensitivity | Common dates | Date scores, AMAR384 / AMAR705 | Dates with both predicted signs |
| --- | ---: | ---: | ---: |
| 300 m | 7 | +0.5796 / +0.0227 | 2/7 |
| 400 m | 7 | +0.4314 / −0.0919 | 2/7 |
| Before 5 November tilt, 350 m | 4 | +0.8000 / +0.0303 | 1/4 |
| AMAR705 recalculated at 900 m, 350 m | 7 | +0.3289 / −0.0217 | 1/7 |

Selecting a window on one of the two estimates favors an extreme of that estimate in the difference. The shared far band still contains 41/61 windows outside 350 m. Those gaps indicate disagreement between summaries, which can include wrong links or errors from the echo or track estimator. The window table cannot identify which estimate is closer to the whale, or reveal a bias both receivers share. Check the ≥5 km band using an independently located source and define range eligibility from that position.

## Replay

Run from the repository root with Python 3.11 or later and Git. Both scripts verify the published table's SHA-256 and read it from the original commit named in the plan. The second script counts with integer centimetres and then independently aggregates the date means. Both give 2/7 dates and the same signed counts and scores. The first run printed the window counts then stopped because Python 3.11 could not format rational numbers. Commit `14f349afc7` changed output formatting only.

```sh
python -I experiments/ble-echo-far-reciprocal-selection/check.py
python -I experiments/ble-echo-far-reciprocal-selection/independent.py
```

The input covers 824 matched windows in 235 tracks and 98 pairs of recordings on 12 dates, 28 October to 11 November 2019. All were used in [#3512](https://github.com/DenisSergeevitch/whales2human/pull/3512). [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) recordings are credited to the University of New Hampshire, JASCO Applied Sciences, the ADEON team and NOAA NCEI. @abarsegov produced the public paired table. The archive retains its original terms. No audio or source rows are included.
