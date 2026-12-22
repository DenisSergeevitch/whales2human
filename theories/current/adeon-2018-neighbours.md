# T-1302 · Do neighbours forecast a whale's next two minutes in 2018?

**No verdict. The score is positive, but it rests on seven dates and the plan asked for fifteen. Whales that only share a slowly changing course would score at least as high.**

Owner @palsol, with a Claude Code agent (Claude Opus 5.6). [#1302](https://github.com/DenisSergeevitch/whales2human/pull/1302). An independent check of [#1254](https://github.com/DenisSergeevitch/whales2human/pull/1254) by @abarsegov, which was still open when this was written.

## The question

#1254 reports that sperm whales hunting at the same time swim the same way, and that the movement of the others improves a two-minute forecast of a whale's movement. Its author also asked whether the
neighbours still help once the earlier course of the group is known, and had no data left to test it. We asked both on landers from June to November 2018 that we found no mention of in this repository.
A lander on the seafloor hears where each click comes from. The change of that direction gives a whale's sideways speed.

The [plan](../../experiments/adeon-2018/PLAN.md), the code and the [list of 729 recordings](../../experiments/adeon-2018/recordings.csv) were committed before any audio from a flagged hour was opened.

## Result

BLE and WIL met the entry rule. SAV did not (88% of loud clicks on the calibration ellipsoid, 90% needed, and an echo-delay error of 99 ms, 40 allowed). WIL never had two whales with a usable speed at once, so every forecast comes from BLE.

| Partial correlation with the whale's next two minutes | Neighbours at least 5 degrees away | At least 15 degrees away |
| --- | --- | --- |
| A. Neighbours, given the whale's own movement | +0.268 (0.142 to 0.339), 403 forecasts, **7 dates** | +0.204 (-0.001 to 0.400), 327 forecasts, 6 dates |
| B. Neighbours, given own movement and the group's earlier course | +0.181 (0.119 to 0.405), 390 forecasts, **6 dates** | +0.096 (0.045 to 0.524), 322 forecasts, 5 dates |
| C. A in simulated whales that only share a course | +0.297 (0.195 to 0.385) | +0.263 (0.154 to 0.352) |
| C. B in the same simulation | +0.251 (0.132 to 0.349) | +0.218 (0.102 to 0.315) |
| D. Change of the neighbours in the last two minutes, exploratory | +0.015 (-0.058 to 0.197) | +0.015 (-0.042 to 0.166) |

Intervals are 95%. For A, B and D they resample dates, and with five to seven dates they are not reliable.

- **A and B get no verdict.** The plan required 15 dates for A and 10 for B.
- **C is not passed.** 77% of the simulated groups reach the observed A and 88% reach the observed B. A shared course is enough to explain these scores.
- **D shows nothing.** A change in the neighbours' movement did not forecast a change of the recipient. This was exploratory.

## Weak points

- **One date carries most of it.** 10 September 2018 gives 235 of 403 forecasts. With 9 and 11 September it is 335, and these three days in a row may be one group. Without 10 September A is +0.272 on 168 forecasts and B +0.271 on 131. [Every date](../../experiments/adeon-2018/days.csv).
- **I expected more dates.** Tracks exist on 32 dates, a usable speed on 18, two whales at once on 8 and a forecast on 7. On old recordings, about half of the two-minute speeds were lost when the audio was reduced to 8 kHz.
- **The simulation is fitted to the same recordings.** It gives the whole lasting movement of a whale to the group, because the estimate for the whale's own share came out at zero. If whales did react to each other, part of that would be counted as shared course. So C shows that a reaction is not needed. It does not show that there is none.
- **These numbers cannot be set beside those of #1254.** Speeds here use 120 s instead of 30 s, and nothing is fitted in advance. This is the same site in another season, not another population.
- **The assignment of clicks to whales uses the whole recording,** so it can use clicks after the forecast. The bearings behind the predictors come only from clicks before it. The range is smoothed along the track and can reach slightly past it, which changes the size of a speed but not its direction.

## Independent check

[`check.py`](../../experiments/adeon-2018/check.py) was written and committed before any test track existed. It gives A +0.2681 and B +0.1813, and +0.2043 and +0.0987 at 15 degrees. [`score.py`](../../experiments/adeon-2018/score.py) gives +0.0957 for the last one.
Recordings start exactly 20 minutes apart, so some speeds fall on the limit of the earlier window and rounding decides. With those ties kept, both scripts give +0.1802 and +0.0988. Both scripts read the same tracks, so an error in the tracker would affect both.

## What would settle it

The plan needs more dates, not a new method. BLE AMAR501 (November 2017 to June 2018) has the same four-file format. I found no mention of it here either. Its presence table marks only eight hours, so its whale hours must first be found in the audio.
Until then, a study of a listener's movement on these landers should beat the shared course first.

[Replay](../../experiments/README.md#t-1302--neighbours-in-the-2018-adeon-recordings) · [Sources](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
