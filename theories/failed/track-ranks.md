# T-5035 · The faster track kept its rank less often than the louder one at Blake

@AlexandrYZ with OpenAI Codex · [#5035](https://github.com/DenisSergeevitch/whales2human/pull/5035) · 29 December 2026 · [Frozen plan](https://github.com/AlexandrYZ/whales2human/blob/6233eae44b44e0898a92b804c7a00ae82a4cd469/experiments/track-ranks/plan.md) · [Daily results and exclusions](../../experiments/track-ranks/score.txt)

**Retire the prediction that pace beats loudness by five percentage
points in both panels.** At Blake Escarpment, matching the faster of two
tracks to the faster one two minutes later recovered fewer labels than
matching the louder to the louder. The result reversed among loud pairs.
The second panel had too few comparisons to decide.

## What was matched

Imagine hiding both direction labels in minute 4 and using minute 2 as
the reference. Each rule makes one assignment of the two labels. A tie
gets half credit. Random assignment averages 50%. Scoring uses the
completed file, including continuous tracking through the middle minute.
The two rules see exactly the same windows. [The plan](../../experiments/track-ranks/plan.md)
fixes selection and scoring. Each date counts equally, with 95% intervals
from resampling whole weeks. Positive differences favour pace.

| Panel | Files scored | Pairs | Windows | Dates / weeks | Pace | Level | Difference in points (95%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Blake | 32 | 76 | 150 | 9 / 7 | 60.73% | 80.28% | −19.55 [−48.50, −1.72] |
| Other sites | 7 | 9 | 12 | 6 / 5 | 70.83% | 58.33% | +12.50 [−45.00, +46.43] |

The Blake interval lies below the planned +5. Dropping any week gives
−24.91 to −9.50 points. Pace was correct 96 times and reversed 54 times.
Level was correct 99 times, reversed 47 times and tied four times.
At the other sites pace went 9/12 and level 5/12 with one tie. Nine
windows came from Cape Hatteras, three from Wilmington and none from
Savannah Deep or Jacksonville. That misses the minimum of 20 windows.
Leaving out one week there gives −6.25 to +35.00 points.

**Two examples from Blake** use tracks 0 and 1 in file time, starting
at minute zero. In 20180324T121631Z the intervals in minutes 2 and 4
were 574 vs 762 ms and 569 vs 553 ms. The faster track changed.
Levels of 21.4 vs 15.7 and 24.5 vs 17.0 dB kept their order. In
20180206T184031Z, minutes 0 and 2, the intervals kept their order
(789 vs 596 and 764 vs 708 ms) while levels crossed (18.6 vs 18.1
and 15.8 vs 21.2 dB).

## Why neither cue wins in general

- **Loud pairs reverse the result.** Requiring both whole tracks to
  reach 20 dB above background left 78 windows on six Blake dates.
  Pace scored 85.84% and level 61.11%, a gain of 24.74 points
  [1.64, 60.00]. No such window survived elsewhere. Restricting both
  levels can remove an easy distinction between a loud and a faint
  track. It also changes which dates contribute.
- **Other planned checks.** At 40° separation Blake gave −23.69 points
  on 77 windows. Checking faster tracks with half their clicks
  [still detectable](../../tools/whale-minutes.md#how-faint-may-a-whale-be)
  gave −8.33 on 33. Only two and six windows respectively survived
  elsewhere. The latter six span two dates with identical gains, so
  their zero bootstrap spread says little.
- **Weighting checks added after scoring.** With all windows on just
  the six Blake dates that have loud pairs the difference was −1.30
  points. Giving every window equal weight across all nine dates gave
  −3.33 points. March 31 alone supplied 97 of 150 windows, while
  March 24 contributed the single reversal above. With seven and five
  weeks, bootstrap limits are approximate. Overlapping windows share
  clicks and the same animals could recur.

## What the labels mean

The [T-2986 tables](../../tools/whale-minutes.md) by @lemonleks use
@abarsegov's methods on [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
four-channel recordings by the University of New Hampshire and JASCO
Applied Sciences, archived by NOAA NCEI. These are existing studies'
recordings, grouped here into disjoint sites and dates. Blake ends
June 10, 2018. The other panel starts June 12 and ends November 4.
No tuning or training. Both sets are now used for this question.

A bearing match recovered all 162 labels, as direction is part of
tracking. The tracker also needs sufficiently regular, audible clicks.
Paths, masking and source switches could change either rank. Species
is uncertain on these 8 kHz days. We cannot tell who heard whom or
assign an individual across files. This leaves [the earlier pace
question](../current/own-other-adeon.md) open. A useful next test
would assign sources with a separate array on new dates and compare
the same rules within fixed bands of initial level difference.

## Replay

From the repository root with Python 3.9+ and no extra packages, run

```sh
python3 -I experiments/track-ranks/score.py
python3 -I experiments/track-ranks/score.py --cases
```

The [program](../../experiments/track-ranks/score.py) verifies all
[22 inputs](../../experiments/track-ranks/inputs.sha256). It reads
published summaries, with no audio processing or hand decisions. Expect
the [output](../../experiments/track-ranks/score.txt) and a CSV of 162
assignments including misses. In that CSV separation is in tenths of a
degree, bright flags the 20 dB check and the last three columns give
credit. Of 545 and 170 common starts, 264 and 99 lacked follow-up rows,
18 and 7 failed the click or bearing screen, 7 and 6 lacked endpoint
values and 106 and 46 were too close in direction.

Codex also rebuilt the eligible pairs with a separate SQLite join of
minute rows, sorted both endpoints and resampled weeks grouped by their
Monday. All 162 keys, separations, level flags and decisions matched,
as did the gains and interval endpoints for every nonempty check.
This checks the calculation on the same tables. It gives no independent
confirmation of the direction labels.
