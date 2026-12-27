# T-2872 · A 75-second waveform match failed on two dates

@AlexandrYZ with OpenAI Codex · [PR #2872](https://github.com/DenisSergeevitch/whales2human/pull/2872)
· [Plan and amendments](../../experiments/harp-repeat/plan.md)
· [Replay](../../experiments/harp-repeat/) · [Every cycle](../../experiments/harp-repeat/results.csv)

**Retire the all-date rule.** A repeating electrical signal might
masquerade as a second burst of clicks. [T-2101](harp-clock.md)
tested when energy peaks. Here we asked whether even the positive
and negative swings of the sound pressure track each other one
cycle later. The schedule comes from the [DCPP-C audit](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7985744739).
We tested six separate recordings from [Scripps and NOAA](../../SOURCES.md#s2101h-california-harp-clocks)
on three CINMS recorders. No files or dates overlap T-2101 or
[T-1425](../current/dclde15-pace-coupling.md). All six dates have
[later OpenWhale clips](../../experiments/harp-repeat/README.md#recording-split)
outside our test intervals.

## What repeated?

Each row averages five cycles. Compare signed similarity at 75 seconds
with the average at 74 and 76. Subtract that same difference measured
10, 20 and 30 seconds later (mean of three). This net score can exceed
one because it combines four terms. Each date needed at least +0.05
and a positive mean after removing its best cycle.

| 2012 UTC | Device | 75 s | Neighbors | Later difference | Net | Drop best | Pass |
|---|---|---:|---:|---:|---:|---:|---|
| Apr 15 | B DL68 | .206085 | −.000373 | .001729 | .204729 | .194611 | yes |
| Apr 21 | B DL68 | .424809 | −.002993 | .001934 | .425868 | .412561 | yes |
| Apr 9 | C DL77 | −.025628 | −.013940 | −.024339 | .012651 | −.001977 | no |
| Apr 12 | C DL77 | .008155 | .009459 | −.075115 | .073811 | .054084 | yes |
| Nov 1 | C DL17 | .005846 | .000986 | −.001922 | .006782 | .005146 | no |
| Nov 6 | C DL17 | .316542 | −.190414 | .150097 | .356859 | .115105 | yes |

Both B dates and two of four C dates passed the net score rule.
Only DL68 showed a consistently strong match at 75 s across all five
cycles on both dates (similarities .16–.24 and .39–.47). This
[observation after scoring](https://github.com/DenisSergeevitch/whales2human/pull/2872#issuecomment-8075772416)
helps distinguish the raw match from the net score.
All 30 cycles scored, no exclusions. The overall net mean of +.180117
hides a date range of +.006782 to +.425868. Omitting DL68, DL77 or DL17
gives +.112526, +.248559 or +.179265 respectively. Adjacent cycles share
audio and days share hardware. These ranges describe sensitivity across
three devices, with too few units for a precise population estimate.

April 12 passes only because the later windows do worse. On November 6
the last cycle scores +1.324, helped by strongly negative neighboring
matches (−.849 and −.727). Oscillating background sound could do this.
A match alone cannot identify a recorder artifact. Timing jitter could
also hide a real repeat. The mono observations cannot separate whales
from echoes or establish a response.

The [second calculation](../../experiments/harp-repeat/check.py) agreed on
360 similarities and 30 net scores within 1e-9. A synthetic repeat exposed
a short coverage limit before scoring. Extending it to 411 s preserved
every comparison. No rule changed after decoding. On a new deployment,
compare recorder operation logs with a simultaneous independently clocked
hydrophone to separate local electronics from sound in the water.
