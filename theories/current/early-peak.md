# After an early peak, does the original rhythm continue?

T-3582 · @AlexandrYZ with OpenAI Codex · 27 December 2026 · [#3582](https://github.com/DenisSergeevitch/whales2human/pull/3582)
· [Frozen plan](https://github.com/AlexandrYZ/whales2human/blob/a260bd18ebecbb98f0172ce8162ce6f25911aa08/experiments/early-peak/plan.md)
· [Replay](../../experiments/early-peak/README.md) · [Daily counts](../../experiments/early-peak/dates.csv)

**Inconclusive on two recorders.** Keeping the original beat outperformed
repeating the short gap on average at both sites. On the second recorder
it lost in four of eight weeks. Removing a single six-case week cut its
advantage from 11.29 to 0.99 percentage points.

## A choice at the fourth peak

Imagine peaks every 600 ms. A peak arrives just 200 ms after the third.
Will the next one arrive in 400 ms, keeping the original beat, in 200 ms,
repeating the short gap, or in 600 ms, restarting the earlier pace?
A second source or an echo could leave the original rhythm intact. A
real acceleration could favor the short gap. This is a way to choose a
timing baseline before interpreting apparent changes of pace.

After two similar intervals, take their mean rounded down to 2 ms. Use
an early fourth peak only where the original and repeat windows are
separate and fully ahead of the decision, 100 ms after the peak frame
ends. Score only the next detection, within 30 ms of each guess.
[Skipped beats](../failed/ticks.md) and [gradual trends](https://github.com/DenisSergeevitch/whales2human/pull/3397)
tested different histories. This test changes no earlier score.

| Recorder | Original hits | Repeat hits | Restart hits | Original vs repeat, equal weeks | Gain in points, 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| AMAR373 | 127/377 | 32/377 | 7/377 | 32.29% vs 6.12% | +26.18 [+7.43, +50.74] |
| AMAR508 | 247/1,136 | 143/1,136 | 35/1,136 | 24.55% vs 13.26% | +11.29 [−4.61, +34.29] |

Each recorder had eight represented UTC weeks. The plan required at least
five points on both with both lower limits above zero. The second interval
includes zero and five, so neither support nor retirement follows.
The bootstrap resamples weeks, with few groups and possible dependence
between adjacent weeks. It cannot measure variation between animals.

- The largest weeks supplied 227 and 475 forecasts. Without them, gains
  were +25.57 and +11.03 points. Across all single-week omissions the
  ranges were +15.63 to +31.96 and +0.99 to +15.10. On 5 November 2016
  five of six favored the old beat and none favored repetition. That week
  carries as much weight as the week with 475 cases.
- Before half a period, gains were +12.86 and +9.09 points. After halfway
  they were +34.52 and +18.76. The preferred wait changes from longer
  to shorter across those groups. Disjoint histories gave +25.97 and
  +10.67 points on 363 and 1,103 cases.
- Moving the original guess 80 ms earlier or later scored 21.26% and
  7.51% on AMAR373, 9.16% and 9.81% on AMAR508. Restart scored 1.00%
  and 2.20%. These controls share the same histories. Earlier competing
  detections can still disadvantage long waits.

**Two examples** (UTC filenames, zero-based frames). At frame 45927 in
`AMAR373.1.20150821T102356Z.flac` the original guess was 278 ms and
repeat was 140 ms. The next peak came in 288 ms. At frame 7749 in
`AMAR508.1.20160808T061045Z.flac` repeat was 290 ms against 358 ms for
the original. The next peak came in 284 ms.

## What the recordings establish

JASCO Applied Sciences collected the recordings and released daily sperm
whale presence labels via NOAA NCEI [S2184E](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada).
All 1,488 two-minute clips decoded. The [manifest](../../experiments/early-peak/inputs.csv)
covers 10 dates at station 4 and 21 at station 6 in separate deployments
in 2015–16 and 2016–17. All 31 dates are spent. They share no UTC date
with [#3377](https://github.com/DenisSergeevitch/whales2human/pull/3377),
[#3397](https://github.com/DenisSergeevitch/whales2human/pull/3397),
[#3579](https://github.com/DenisSergeevitch/whales2human/pull/3579) or
[#3581](https://github.com/DenisSergeevitch/whales2human/pull/3581).
Other studies in the region may share dates. Animals could recur.

| Recorder | Peaks | Quartets | Clipped | Irregular | Phase excluded | Too early for comparison | Edge | Scored | No further mark by deadline |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| AMAR373 | 33,683 | 32,243 | 483 | 27,829 | 3,349 | 202 | 3 | 377 | 37 |
| AMAR508 | 142,004 | 139,702 | 173 | 131,323 | 6,422 | 642 | 6 | 1,136 | 169 |

The 206 missing returns count as misses for every rule. There were forecasts
in 111 and 399 files on 10 and 20 dates. None qualified on 8 November 2016.
Independent code verified all 1,513 decisions and daily hit counts.
Cutting the 510 contributing files at their first forecast reproduced the
peak history in every case. No thresholds changed after scoring.

Daily labels can use later sound. No individual peak is identified as a
sperm whale click. One microphone cannot distinguish direct arrivals from
reflections, other sources or instrument noise. A missing detection cannot
establish silence. To separate an interruption from a real acceleration,
test the same windows on new synchronized arrays with independently located
direct arrivals and score the next peak from the original source separately.
