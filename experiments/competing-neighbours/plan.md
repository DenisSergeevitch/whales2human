# Which neighbour predicts B's next minute of clicks?

28 December 2026 · @levdikpavel with OpenAI Codex · exploratory

[Shared reach](../../discoveries/shared-reach.md) and
[nearest versus group depth](../../theories/current/early-bearing.md)
share Blake Escarpment recordings with us. When estimated distance
and angle from the recorder pick **different** neighbours, a local
interaction predicts that B's next click interval will lean toward
the one nearer in space, beyond their equal average. Mixing of tracks
at the receiver could favour the one nearer in direction. Shared prey
or a common hunting phase could favour neither.

[#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331)
found little help for pace. [Two companions](../../theories/current/pace-depth-choice.md)
used pace to choose a depth on these recordings. Here geometry chooses
a pace. [Group agreement](../../theories/failed/group-pace-agreement.md)
excluded this site. [Which track stays nearest](https://github.com/DenisSergeevitch/whales2human/pull/3919)
concerns range noise in a [single-click test](../../theories/failed/heard-click.md).
See the [listener guide](../../theories/current/listener-summary.md)
and [forecast limits](../../theories/current/listener-map.md).

## One reused sample

Use [these 14 files](inputs.sha256) at 3ff7e0f88bc67218d07ff025f83c3a001a3cfa13.
[T-2986](../../tools/whale-minutes.md) by @lemonleks, tracking by
@abarsegov. University of New Hampshire and JASCO Applied Sciences
with the ADEON team via NOAA NCEI, [2020](https://doi.org/10.25921/0ysj-0c90).
[SADEON terms](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
apply. The [day table](../whale-minutes/days.py#L98-L105) also credits
Martin and Miksis-Olds [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata).
Only use day kind, which comes from tracks. No new audio.

All listed BLE dates in each span, inclusive, no fitting or holdout.
I saw the earlier work, including [T-3795](../../theories/failed/pair-drift.md)
and its review about block weights. I counted coverage at one and two
minutes, checked geometry and the size of the forecast steps. I have
not compared B's outcomes to these predictions. Other minutes can reuse
the same outcomes as history. [All dates are spent](../../SOURCES.md#which-recordings-overlap).

| Recorder | UTC dates | kHz | Forecasts | Next minute | Two ahead |
| --- | --- | ---: | ---: | ---: | ---: |
| BLE2017-501 | 20171202–20180604 | 8 | 1 | 1 | 0 |
| BLE2018-508 | 20180614–20181029 | 8 | 40 | 35 | 23 |
| BLE2018-384 | 20181107–20191111 | 16 | 43 | 38 | 22 |
| BLE2019-705 | 20191028–20201127 | 16 | 31 | 28 | 17 |

Keep whole files on their UTC start date. Join consecutive dates with
issues across all four recorders into blocks. This groups shared views
of autumn 2019. No decision window crosses midnight. Animals can recur.
These are the blocks, in YYYYMMDD, with ranges inclusive.

```text
20180331 20180909–20180911 20181129 20181218 20190410 20190616
20190826 20191003 20191030–20191102 20191105 20200608–20200609
20200615 20200704 20200706
```

## From minutes to decisions

- Each recording has four synchronized channels on one recorder clock.
  No offset, alignment across recorders or bound on arrival at B.
  A track is a file-local direction from overlapping 60 s detection
  windows at 30 s steps. [Echo removal](../whale-minutes/listen.py#L143-L177)
  and [copy rejection](../whale-minutes/tables.py#L66-L76) leave possible
  swaps and mixed tracks. Full track membership, quality, fitted angles,
  timing of detected clicks, file fit and day labels are retrospective.
  Compare conditional forecasts on the printed rows only.
- Follow the [table screens](../../tools/whale-minutes.md#columns)
  and [known faults](../../tools/known-faults.csv). File fit ≥70,
  omit days marked other. Empty kind allowed, including both 8 kHz
  deployments. Require steady ≥60 and 0.5 ≤ uneven <10 per track.
  Use the corrected BLE501 vertical, period-specific BLE384 lean
  and BLE705 at 868 m as in these tables. Never join positions across
  recorders or use old doubly projected ranges, speed errors or north.
- For each complete minute m (zero-based, half-open, from file start)
  with one more full minute scheduled by file seconds, issue at
  t = 60(m+1) seconds. A pace requires ≥15 clicks and a published
  interval, the median of at least five steady gaps ending in the
  minute. Read in integer milliseconds. Every contender including B
  needs pace, height, bearing, depth and horizontal range in m and
  [first window centre + 150 s ≤ t](../prefix-replay/README.md)
  for five possibly complete windows. B also needs pace in m−1.
  Missing required values fail. Do not use last track minute.
- Follow [pair geometry](../whale-minutes/pairs.py#L20-L32). For
  horizontal ranges r,s, depths z,w, bearing difference d and
  heights h,j, use distance sqrt(r²+s²−2rs cos d+(z−w)²) in m
  and angle acos(sin h sin j + cos h cos j cos d) in degrees,
  clamping to the valid domain. Round to metres and tenths of a
  degree respectively, nearest even. Among tracks at angle ≥15°
  from B take A with smallest distance, C with smallest angle.
  Break ties by lower numeric ID. Need at least two alternatives,
  strictly shorter BA and strictly smaller angle BC, and angle AC
  ≥15°. No retries. Keep equal paces. One decision per B and m.
- B's history H = (3B[m]+B[m−1])/4 puts most weight on its last
  minute. Use the one-tenth pull of [T-2904](../early-bearing/plan.md#forecast-and-decision)
  as a modest fixed alternative. Predict .9H + .1A[m] for distance,
  .9H + .1C[m] for angle and their mean for the pooled prediction.
  Swapping A and C interchanges the two rivals, keeping the shared
  forecast and all observations fixed. Also compare H and B[m].
  Score absolute error in ms on B[m+1] with the same pace screen.
  Report missing follow-up by A faster, tied or slower. No silence
  claim. Delete later minutes and replace m+1 with fabricated values
  to check the cutoff on the tables.

## What could this study detect?

Positive gain means pooled error minus distance error. Average rows
within date, dates within block, blocks equally. The smallest useful
saving here is 1 ms, one printed unit and the shift produced by a
20 ms difference between A and C. The per-row ceiling is |A−C|/20
by the triangle inequality. Show its weighted mean and bounds when
every missing gain is plus or minus its ceiling.

With 14 blocks, ≥11 positive gains (ties lose) give one-sided exact
p≤.05 for independent fair signs. Binomial upper tails for win chances
.50, .60, .75, .80 are .0287, .1243, .5213, .6982. Without one block,
10/13 gives .0461, .1686, .5843, .7473. Further conditions can only
lower power. Proceed to test one forecast on reused rows. No inference
about absent responses, no new progress check.

Retire the adjustment for nonpositive mean gain. To call it a candidate
require ≥1 ms, ≥11 wins, a positive lower endpoint (20,000 draws of
14 sorted whole blocks with replacement using CPython 3.11
Random(2904).choices, sorted means at indices 499 and 19499),
positive gains after deleting any one block and under equal row
weights, smaller loss than angle, H and B[m], and greater gain forward
than backward. Otherwise inconclusive. Use exact comparisons for ties.

## Try to disprove it

Keep original block membership. Report each block, recorder, sperm
days, equal rows, dropping all blocks with fewer than five scored
decisions and dropping both overlapping deployments' shared block.
Repeat on the rows where B's previous change already pointed towards
A over C, (B[m]−B[m−1])(A[m]−C[m]) > 0, and the rest. Predict B[m−1]
on the scored triples with B[m+1] replacing the older history in H
as a time-reversed control. Also score the original forecasts against
B[m+2] if that minute is full and paced. Repeat selection without
the steady and uneven screens to assess dependence on later quality.

Can A and C trade places? Freeze the two nominations and allow each
of their horizontal ranges and B's to vary independently by ±15%
at fixed depth and bearing. This stress range is motivated by
[T-3145](../../theories/failed/heard-click.md), not a confidence bound.
Minimize BC²−BA² before rounding. For fixed A,C the difference is
linear in B's range so test both ends. For each end maximize BA² at
an endpoint and minimize BC² at B's range times cos d clipped into
C's interval. Report gains on strictly stable rows and the remainder.
Check against a second implementation using Cartesian coordinates.

From the root run `python3 -I experiments/competing-neighbours/score.py --rows FILE`
to export every issue, prediction and miss outside the checkout.
Independently rebuild nominations, exact gains and the sign count
using `python3 -I experiments/competing-neighbours/check.py --rows FILE`.
