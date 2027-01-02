# T-3781 · Do clicks slow on the way back up through the same depth?

Performed by: @weals-theater (with OpenAI Codex) · 27 December 2026

**The predicted slowdown missed the planned threshold.** Across 405
tracks with a return through the same estimated depth, the upward
interval was about **3.04% longer** after accounting for a common trend
over time. We asked for at least 0.05 in log interval (5.13%). The
95% block range in log units was +0.0078 to +0.0528. The data do
not rule out that size of effect either.

[Plan before scoring](https://github.com/weals-theater/whales2human/blob/4d382dc1a5f1d59d7a2dfd69bd8e4cbf536051f8/experiments/depth-return/plan.md)
· [Scores](../../experiments/depth-return/result.txt)
· [Every date](../../experiments/depth-return/daily.csv)
· [#3781](https://github.com/DenisSergeevitch/whales2human/pull/3781)

## The comparison

[Two tag studies](https://github.com/DenisSergeevitch/whales2human/pull/2463)
[disagreed](https://github.com/DenisSergeevitch/whales2human/pull/2465)
on click pace in transit. [T-2991](adeon-updown-pace.md) compared
different tracks at similar depths. Here the two passes have to be
inside **one track**. A turn during a hunt can differ from a whole
descent and ascent. We need the later minutes even to select a return.
This is exploratory, on previously studied recordings. There is
no test of a listener, a particular message or a future prediction.

Use @lemonleks’s [minute tables](../../tools/whale-minutes.md) from
the [32 deployments](../../experiments/whale-minutes/recorders.csv)
at f3593cc7. One track is a direction followed in one recording.
It can merge animals or change owners. Do not transfer track numbers
across analyses. We required a recorded day label other than “other”
(including an inconclusive label), fit ≥70, unevenness from 0.5 to
below 10 and ≥60 steady intervals. In sequence, these rules remove
240, 19 and 2,204 of 15,832 tracks. Of 13,369 retained, 4,046 have a
minute with both depth and interval. Just 1,920 have four in a row.

Find two nonoverlapping minute-to-minute steps through a common
depth, one down and one up. Each step must span ≥18 m and the two
ranges must overlap by ≥10 m. All intervening minutes need both
measurements. Of 13,493 candidate pairs before the depth conditions,
take one qualifying pair per track by greatest overlap, shortest
time between the steps and earliest start. No interval magnitude
decides between pairs.

At the middle of the shared range, interpolate time and log interval
linearly on each step. Neither is a direct measurement at the crossing.
Take the upward value minus the downward one for both log interval Y
and time T in minutes. Down first gives positive T. Within each order
give each file-start UTC date equal weight, then tracks on it equal weight.

| Order | Tracks | Dates | Seven-day blocks | Mean T | Mean Y |
|---|---:|---:|---:|---:|---:|
| Down first | 226 | 57 | 36 | +2.776 | +0.00413 |
| Up first | 179 | 47 | 30 | −2.604 | +0.05417 |

Solve the two equations **mean Y = D + G × mean T**. They give
D = +0.02995 and G = −0.00930 per minute. The unadjusted mean across
dates is +0.02928. Different effects by order are also possible.
Two means determine two numbers exactly, so this fit cannot test the
assumption of common drift. For example, setting D to zero and
allowing slopes of +0.00149 and −0.02080 in the two orders fits just
as well. The slopes are hypothetical, chosen after the score.

## How much support is there?

The 405 selected tracks come from 303 files, 65 dates and 42
seven-day blocks. All 10,000 whole-block draws had both orders.
Dropping any block gave D from +0.02406 to +0.03412. Blocking
preserves the two views of a date together. It cannot establish
independent animals. Individual returns point both ways. In BLE2019-705,
9 June 2020 at 01:19:56 UTC, track 6 gives −0.452. In BLE2018-384,
25 November 2018 at 05:06:18 UTC, track 2 gives +0.691.

| Planned change | Returns | D |
|---|---:|---:|
| Through 2018 | 178 | +0.02962 |
| From 2019 | 227 | +0.03006 |
| Blake Escarpment | 396 | +0.03087 |
| All other sites together | 9 | +0.01056 |
| Require “sperm” day | 258 | +0.03098 |
| Track has pulse spacing | 140 | +0.02892 |
| No other track in the file | 21 | +0.03861 |
| At least 30 clicks at all four endpoints | 383 | +0.02669 |
| One recorder per contributing date | 305 | +0.03077 |
| Require 36 m steps | 179 | +0.03459 |
| Require 20 m overlap | 313 | +0.04075 |
| Require both | 163 | +0.04207 |

Eight deployments contribute. At Blake, three with over 100 returns
each give +0.0052, +0.0306 and +0.0529. Outside Blake there are only
**two** up-first returns. A site comparison cannot establish transfer.
The day rule uses the whole day, including later tracks, as in
[T-3774](https://github.com/DenisSergeevitch/whales2human/pull/3774).
Partial dates enter as recorded. The recordings were selected by
hour and shorter tracks are missing.

## Could a measurement effect imitate this result?

In [tables.py](../../experiments/whale-minutes/tables.py), depth needs
at least eight echo pairs from a train chosen anew each minute. The
interval needs five steady gaps **ending** in that minute. The two
summaries may cover different clicks, and their times within the
minute are lost. The total click count is not the echo count.

**Depth stress.** Add the indicated amount with either sign independently
to each usable minute, then reselect and interpolate. These are
illustrations, not calibrated sensor errors. Table entries show the
middle 95% and median of 1,000 trials. All retained both orders.

| Depth stress | Median fraction of original pairs selected unchanged | D, median (central 95%) |
|---|---:|---:|
| ±5 m, planned | 78.3% | +0.0292 (+0.0180, +0.0403) |
| ±10 m, post hoc | 61.5% | +0.0178 (+0.0046, +0.0301) |
| ±20 m, post hoc | 43.1% | +0.0130 (−0.0008, +0.0266) |

At ±5 m, 242 of 405 original pairs still qualify under all 16 choices
of endpoint errors, before competing pairs. At ±20 m the median
number selected grows to 723. Noise itself can create apparent
turns. The [table guide](../../tools/whale-minutes.md#what-the-tables-cannot-say)
reports depth errors of this order in a simulation. Real errors can be
correlated between minutes and larger still.

**Post hoc matching and timing checks.**
[Choices](../../experiments/depth-return/alignment.md) ·
[Output](../../experiments/depth-return/alignment.txt)

- Restricting both orders to the same 39 dates gives +0.02488.
  Fitting each date separately gives 25 positive values out of 39.
  Requiring the same recorder too gives +0.02163 across 42 recorder-days.
  Dropping any recorder from the full sample gives +0.01685 to +0.04255.
- Moving measured intervals by ±15 s along their own two-point lines,
  using only the 284 returns with room on both sides, gives +0.03861
  and +0.03410, with +0.03635 at zero. Smaller shifts are in the
  output. This moves the interpolation point. It cannot change the
  clicks that entered a minute.
- Suppose log interval changes by −0.001 per metre, with no directional
  term. If the interval represents a time h seconds later than the
  depth, a falling depth increases the apparent interval and a rising
  depth decreases it. Extending each slope through both endpoints
  reproduces D at h = 15.93 s. **This attempt fails physically.**
  The smallest projected depth is −37.95 m.
- A [second post hoc construction](../../experiments/depth-return/turn-note.md)
  stays within the observed depths by following the next measured
  step, then holding the last depth constant. At +33.38 s and a common
  trend of −0.00879 per minute it reproduces both order means exactly.
  [Minimum depth is now 26 m](../../experiments/depth-return/turn.txt).
  But a further [timing check](../../experiments/depth-return/support.py)
  finds only 30 seconds of track coverage in an endpoint minute of
  **11 returns**. A common separation of 33.38 s cannot fit inside all
  these windows. Neither construction demonstrates an actual delay.
  Both concern the two means alone.
- The largest apparent step is 414 m in one minute. Requiring every
  step between endpoints to stay at or below 150 m per minute retains
  355 original returns with D = +0.02871. Reselecting with this condition
  gives 363 and +0.02967. At a 300 m cap the values are 399 and +0.02984,
  or 400 and +0.02992. These are stress tests of measured changes.

Next, keep timestamps of the individual echoes and steady intervals.
Estimate depth and pace on the same clicks, check assignment across
a turn, and repeat on data with independently measured depth outside
Blake. A positive estimate here cannot establish a change in behaviour
with direction, a complete dive or a communication signal.

## Replay

Python 3.12, NumPy 2.3.5, repository root. The [98 digests](../../experiments/depth-return/inputs.sha256)
cover the tables from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings). Credit the University
of New Hampshire and JASCO Applied Sciences, NOAA NCEI and the
processing by @lemonleks using methods of @abarsegov. No new audio.

```sh
d=experiments/depth-return
python3 -I "$d/returns.py" | diff -u "$d/result.txt" -
python3 -I "$d/returns.py" --dates > ../by-date.csv
python3 -I "$d/check.py"
python3 -I "$d/check.py" --sperm
python3 -I "$d/returns.py" --pairs > ../vector.csv
python3 -I "$d/check.py" --pairs > ../rational.csv
python3 -I "$d/alignment.py" | diff -u "$d/alignment.txt" -
python3 -I "$d/turn.py" | diff -u "$d/turn.txt" -
python3 -I "$d/support.py"
```

The vector calculation verifies the linear drift and depth controls
and a +0.05 injection. A separate Codex implementation uses rational
interpolation weights and solves the two equations directly. Its first
reading excluded blank day labels and reproduced the 258-return
“sperm” sensitivity. An empty label is an explicit inconclusive entry,
as distinct from a missing day record. Including it reproduces the main
405 keys, steps, T and Y to 12 decimal places, the block interval and all
42 deletion signs. This checks arithmetic on the same recordings.
