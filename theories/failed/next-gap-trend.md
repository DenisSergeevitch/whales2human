# T-3397 · Three changing intervals did not justify a fourth step

**Retire the prediction.** When three gaps between peaks got steadily
shorter or longer, repeating the last gap beat extending the trend.
Extension cost **7.07 ms** per forecast on one recorder and **6.71 ms**
on the other, giving each week equal weight. We had asked it to save
at least 2 ms on both. Even reversing the step lost to holding steady.

@AlexandrYZ with OpenAI Codex · 26 December 2026 · [#3397](https://github.com/DenisSergeevitch/whales2human/pull/3397)
· [Plan before scoring](https://github.com/AlexandrYZ/whales2human/blob/fc52b6da5a553fe08e0e5389906a78f4af12a164/experiments/next-gap-trend/plan.md)
· [Replay](../../experiments/next-gap-trend/) · [Daily counts](../../experiments/next-gap-trend/dates.csv)

## When a trend turns

At station 4 on 1 August 2016, gaps of 538, 526 and 502 ms suggested
another 18 ms drop. The next gap was 478 ms. Extending to 484 ms beat
repeating 502 ms. One peak later the history was 526, 502 and 478 ms.
Extension now predicted 454 ms. The next gap was **508 ms**, a miss of
54 ms against 30 ms for repeating the last gap. The six detections
start at frames 2844, 3113, 3376, 3627, 3866 and 4120 of
`AMAR511.1.20160801T160407Z.flac` (2 ms per frame).

This matters when evaluating whether a second sound improves a timing
forecast. [Array pace](../current/array-pace.md) used a median and
[the stereo test](../current/stereo-spacing.md) allowed a partial
pace change. [BOMBYX](bombyx.md) found last-gap repetition competitive
in a two-return test. Here we test the train's own recent timing alone.
A future comparison should include the last gap even when the train
appears to be speeding up or slowing down.

## Four forecasts at the same instant

At the end of the 100 ms peak check after mark four, take the last
three gaps x, y, z. Extend z by half the change from x to z, repeat z,
use the median y, or subtract the same half-change. Score the first
further detection, including early competitors. Cap absolute errors
at 100 ms and charge all four 100 ms if none appears in 1.3 s.
The [plan](../../experiments/next-gap-trend/plan.md) specifies the
detector and exclusions. No fitting, substitutions or rule changes.

| Recorder | Forecasts | Weeks | Extend (ms) | Repeat (ms) | Median (ms) | Reverse (ms) | Gain of extension vs repeat (ms), 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| AMAR370 | 1,260 | 27 | 58.05 | 50.99 | 55.93 | 57.32 | −7.07 [−10.81, −4.22] |
| AMAR511 | 3,633 | 26 | 53.12 | 46.41 | 50.41 | 50.30 | −6.71 [−7.84, −5.61] |

Each recorder cleared 100 forecasts and ten weeks. Both upper bounds
fell below +2 ms. Intervals resample whole UTC weeks 10,000 times.
Weeks can share weather and animals. These ranges describe variation
across sampled weeks, with no estimate of between-population variation.

- In raw counts, extension landed within 20 ms on 451 versus 590
  repeats at AMAR370, and 1,150 versus 1,637 at AMAR511. Median and
  reversal had 424 and 406 hits, then 1,266 and 1,214.
- Omitting one week at a time gave gains of −7.46 to −5.76 ms and
  −6.98 to −6.46 ms. Removing the busiest week (167 and 303 cases
  respectively) gave −7.09 and −6.75 ms.
- Keeping only nonoverlapping histories and follow-up left 563 and
  1,791 forecasts. Gains stayed negative at −6.13 and −6.60 ms.
  Shortening alone gave −9.11 and −7.11 ms (655 and 2,019 cases).
  Lengthening gave −5.88 and −6.70 ms (605 and 1,614).

## What the recorders cover

JASCO Applied Sciences' [S2184E recordings and daily labels](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada),
hosted by NOAA NCEI, supplied two separate periods. The earlier
[fade study](https://github.com/DenisSergeevitch/whales2human/pull/3377)
used other deployments at these stations. We excluded all 416 of its
dates across stations. The only remaining incomplete day, 22 August
2015, supplied four of eight slots and was excluded. All 1,560 selected
prefixes decoded for 120 s. Their PCM hashes were unique across this
set and the 2,688 previous prefixes. All 195 dates are now used.

| Station, selected UTC span | Files with cases / all | Dates with cases / all | Marks | Quartets | Clipped | Irregular | No strict trend | Short coverage | No further mark among forecasts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 6, Aug 2015–Jun 2016 | 134/656 | 60/82 | 53,007 | 51,039 | 0 | 48,511 | 1,257 | 11 | 67 |
| 4, Aug 2016–Jun 2017 | 329/904 | 92/113 | 105,066 | 103,149 | 0 | 95,493 | 3,995 | 28 | 176 |

The final column stays in the score. A missing detection cannot establish
silence. Day labels can depend on later audio. Individual peaks on these
days may come from other animals, reflections or machines. Selecting
monotone intervals can pick out jitter in the final peak, in which case
extending it magnifies the error. We cannot distinguish that account
from real changes of pace here. On fresh synchronized arrays, compare
the same forecasts for independently assigned direct arrivals and for
all peaks on one channel. No recipient, hearing or response was measured.
