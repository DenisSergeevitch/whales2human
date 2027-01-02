# Geometry recovered catalogue partners on eight dates

[Plan](id-landgeo-plan.md) · [Code](id_landgeo.py) · [Dates and omissions](id-landgeo-summary.csv) · @alitsvin with Codex

The planned joint score recovered **61.20% against 43.24% expected
by chance** with equal date weights. Distance alone did better
(67.25%). These are retrospective matches within the paired catalogue
of [#3512](https://github.com/DenisSergeevitch/whales2human/pull/3512).

For each track take the first AMAR384 window with a rival within
30 seconds in the same file pair. Compare the nearest AMAR705 window
of each listed track, including its own. This left 178 of 235 tracks,
458 alternatives in 58 of 98 file pairs and eight of 12 dates.
Estimate the bearing rotation on other dates only. Combine angular
error in radians with absolute log horizontal distance ratio by
Euclidean norm. No minimum tied.

| Weight | Angle | Distance | Joint | Chance |
|---|---:|---:|---:|---:|
| Each query | 97/178 | 123/178 | 117/178 | 41.63% |
| Each date | 51.85% | 67.25% | 61.20% | 43.24% |
| Each recording pair | 54.22% | 70.06% | 64.43% | 43.81% |
| First query per recording component | 30/58 | 43/58 | 35/58 | 45.98% |

No recording crossed training and test dates. The 58 supported pairs
formed 58 separate recording components. The joint advantage ranged
from 14.84 to 20.89 percentage points after dropping single test
dates. It was negative on 5 and 6 November and zero on 11 November.
The [parent plan](https://github.com/abarsegov/whales2human/blob/a7cc155c5ab97f859d3a953fcb4e50cdaed01c11/experiments/two-landers/plan.md)
allows an AMAR384 turn on 5 November. This test kept a single training
rotation. It cannot attribute the reversal to that turn.

**Selection matters.** The [table builder](https://github.com/abarsegov/whales2human/blob/a7cc155c5ab97f859d3a953fcb4e50cdaed01c11/experiments/two-landers/table.py)
links click patterns, then retains windows with enough matched clicks
and consistent echo geometry on both sides. Time itself is a median
of matched 705 arrivals. Thus even the 384 query window depends on
its partner. The true answer is always present. This cannot validate
individual identities, rejection of missing sources or absolute range.

## Post-result refit before 5 November

After seeing the reversal, we [restricted](id-landgeo-preturn-plan.md)
training and testing to earlier dates. The [refit](id-landgeo-preturn.csv)
covered 145 queries across 44 recording pairs on five supported dates.
With equal day weights, bearing recovered 87.42%, range 68.88% and
joint 88.02% against 40.37% by chance. On those same five test dates
the original mixed-period training gave 54.85%, 68.88% and 69.80%.
Only rotation changed for these queries. The earlier refit recovered
41/44 first queries per recording component jointly. Reusing these
selected dates cannot establish that the turn caused the difference.

## Replay

Credit @abarsegov for [the derived table](https://github.com/abarsegov/whales2human/blob/a7cc155c5ab97f859d3a953fcb4e50cdaed01c11/experiments/two-landers/table.csv.gz),
the University of New Hampshire, JASCO Applied Sciences, ADEON and
NOAA NCEI for [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
Python 3 standard library. The script checks the compressed SHA-256.
A separate NumPy recount using integer tenths of seconds and complex
rotations matched all daily scores.

```sh
python3 -IB experiments/id_landgeo.py ../inputs/landers3512/table.csv.gz
git diff --exit-code -- experiments/id-landgeo-summary.csv experiments/id-landgeo-preturn.csv
```
