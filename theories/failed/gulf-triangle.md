# The Gulf click test could not distinguish the proposed alignments

T-996 follow-up - @ivanbaluta - [#4388](https://github.com/DenisSergeevitch/whales2human/pull/4388)
- [Plan before matching](https://github.com/ivanbaluta/whales2human/blob/851bafcd5b739581e849f28916eb2c420ec291a8/experiments/gulf-triangle/plan.md)
- [Replay](../../experiments/gulf-triangle/README.md)

**On this encounter the click counts could not distinguish the
four proposed schedules from arbitrary nearby offsets.** The
proposed counts were common among local alternatives. No two
early estimates qualified to predict the third pair. Two late
pairs lacked enough usable intervals even for a perfect match.
We retire this selection rule. All four schedules remain unresolved.

## Why use the third tag?

Three tags recorded one encounter on 11 September 2002 in the Gulf
of Mexico. The published start times disagree. Even the two close
sets of times changed [145 of 1,840 windows](coda-1393.md).
[Matching depth to a plot](gulf-tag-depth-clock.md) favoured a
later origin for A. That fit is used in the
[seven Gulf starts](../current/first-click-cue.md#seven-gulf-starts-on-the-depth-plot).
Can the listed clicks support that alignment without using depth?

We tested the [T-996 joint fit](gulf-tag-depth-clock.md#does-b-mainly-need-a-time-correction)
because it supplies the offsets actually used for those
[seven starts](../../experiments/gulf-first-click/plan.md#inputs-and-pairing).
The "Both" row adjusts time and depth together. Adding its
+24, +51 and +15 s to Later A gives 40164, 37731 and 38055 s.
The "Time" row (+33, +63 and +24 s) held depth fixed and had
larger late depth errors on all three tags. A good fit to that
plot still leaves the physical clock uncertain.

The [earlier search for copies](thirty-checks.md) needed eight
consecutive matching gaps. A lost or extra click can break a run.
Here we ask whether ten clicks within a 20 s block agree on the
delay to within a total width of 10 ms. Other marks can intervene.
This offline check never uses an absence of marks as silence.

The [plan](../../experiments/gulf-triangle/plan.md) gives the sources,
schedules and limits. For AB, subtract a time on B from a time on A.
If A and B recorded the same event, sound propagation can still
shift that difference. If the delays behaved like fixed differences
of file origins, early AC minus early AB should predict late BC.
Test each choice of omitted pair. The three tests share all three
lists. This is one reused encounter and the earlier results were known.

## Which timings found repeated matches?

Each cell counts ten-minute intervals with at least one matching
block. Use the same eligible blocks for every choice within a row.
Search within 3 s of each candidate and repeat after moving the
centre by -45, -15, +15 and +45 s. Require at least three intervals
and a strict win over all other distinct centres.

| Period and pair | Field | Article | Later A | Depth fit | Best shifted | Eligible blocks | Outside extent / too few X marks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Early AB | 5 | 5 | 5 | 5 | 9 | 425 | 264 / 211 |
| Early AC | 10 | 10 | 9 | 10 | 12 | 481 | 182 / 237 |
| Early BC | 11 | 12 | 12 | 12 | 14 | 560 | 91 / 249 |
| Late AB | 0 | 0 | 0 | 0 | 1 | 180 | 174 / 396 |
| Late AC | 2 | 2 | 0 | 1 | 3 | 180 | 174 / 396 |
| Late BC | 0 | 0 | 0 | 0 | 1 | 33 | 21 / 696 |

For example, the first early AB match around the depth fit came in
native block 296 on A, counting from zero. There were seven such
blocks in five intervals. Moving the article's AB offset from 900
to 915 s gave twelve blocks in nine intervals, starting at block
161. The other early winners were 1155 s on AC and 369 s on BC.
Dropping one occupied interval leaves 8, 11 and 13 respectively
before any comparison with rivals.

On late AC, 1305 s was the sole leader with three intervals
against two for the best proposal. It met step 4. It was a
shifted control and no early estimates predicted AC. The other
two late pairs had no qualifying centre. There is no transfer
error to report.

## How often would arbitrary offsets do as well?

This check follows [the independent review](https://github.com/DenisSergeevitch/whales2human/pull/4388#pullrequestreview-6527114163).
We already knew the outcome. For each early pair keep the same
eligible blocks. Score offsets at multiples of 6 s up to 300 s
either side of each proposal. Keep each offset once and require
full coverage of every search window on the other list. The
[replay](../../experiments/gulf-triangle/README.md#clarifications-after-review-28-december-2026)
gives the exact rules and prints the full frequency distributions.

| Pair | Local offsets | Median count | Best proposed count | Below / equal / above that count | At least three intervals | Best count at least 100 s from every proposal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| AB | 236 | 5 | 5 | 75 / 59 / 102 | 224 | 9 |
| AC | 220 | 9 | 10 | 121 / 47 / 52 | 220 | 13 |
| BC | 110 | 11 | 12 | 63 / 17 / 30 | 110 | 15 |

For example, 161 of the 236 local AB offsets scored at least
five intervals. Even 100 s or more from all proposals the best
count equalled the leading AB shift and exceeded the leading AC
and BC shifts. Steps of 5 and 7 s gave distant maxima of 10 and
11 on AB, 13 on AC and 16 and 15 on BC.

The original comparison gave the shifted group more chances.
Article and Later A also share one BC offset. To measure the
effect of group size, assign local offsets uniformly to two
disjoint groups of the original sizes. Count all possible draws.
A group can have a higher maximum with two centres tied for first.
Step 4 requires **one** leader with at least three intervals.

| Pair | Proposed / shifted group sizes | Higher maximum, shifted | Higher maximum, proposed | Step 4 leader, shifted | Step 4 leader, proposed |
| --- | ---: | ---: | ---: | ---: | ---: |
| AB | 4 / 14 | 67.0% | 13.7% | 43.8% | 12.5% |
| AC | 4 / 16 | 69.4% | 11.9% | 43.9% | 11.0% |
| BC | 3 / 10 | 62.9% | 14.4% | 45.7% | 13.7% |

At steps of 5 and 7 s the shifted group had the higher maximum
in 65.1-69.3% of draws across pairs. On late AC at step 6 s,
only 8/199 offsets reached three intervals, yet the 16-member
group supplied a step 4 leader in 35.5% of draws.

These rates describe random groups on these lists. The actual
controls had fixed spacings around the proposals and some bands
overlap. The rates cannot serve as p-values for the schedules
or be multiplied across the three pairs sharing one recording.

## Did the same delay recur?

A 10 ms match within a block still allows the delay to move
across a 6 s search band between blocks. Take one median hit
delay per ten-minute interval. At the leading early shifts,
even the densest 50 ms window held few of those medians.

| Pair | Leading shift (s) | Span of interval medians (s) | In one 50 ms window |
| --- | ---: | ---: | ---: |
| AB | 915 | 5.918 | 1/9 |
| AC | 1155 | 5.312 | 2/12 |
| BC | 369 | 5.577 | 1/14 |

Across the 11 distinct proposed offsets only one to three
intervals agreed within 50 ms at any offset. Similar rhythms
can give local coincidences without a repeatable delay. Changing
paths could also spread arrivals. These counts cannot identify
which mechanism produced the matches.

At 30 ms the test was close to saturation. Early AB gave 15-17
intervals and AC 16-20. Every BC centre filled all 22 possible
intervals. The one-interval difference on AC (20 vs 19) provides
little discrimination. All late maxima were ties. Neither width
gave a prediction for any rotation.

## Could the late test have passed?

We already knew the 33 eligible late BC blocks occupied just
two ten-minute intervals when we wrote the post-score
[coverage check](https://github.com/ivanbaluta/whales2human/blob/381f52c0f112fd7ef3b343077ae1d8f8734d3d1f/experiments/gulf-triangle/README.md#coverage-check-added-after-scoring-28-december-2026).
For each eligible X block we counted whether the whole translated
26 s window on Y even contained ten retained marks. Each hit needs
that many since the retained marks are at least 200 ms apart.
Count ten-minute intervals containing any such opportunity. These
are **upper bounds**, before testing agreement on a delay.

| Period and pair | Field | Article | Later A | Depth fit | Shifted range |
| --- | ---: | ---: | ---: | ---: | ---: |
| Early AB | 17 | 17 | 18 | 18 | 17-18 |
| Early AC | 20 | 19 | 21 | 21 | 19-22 |
| Early BC | 22 | 22 | 22 | 22 | 22 |
| Late AB | 0 | 0 | 2 | 2 | 0-2 |
| Late AC | 4 | 4 | 3 | 3 | 3-4 |
| Late BC | 2 | 2 | 2 | 2 | 2 |

The 30-block minimum missed this limitation. Two of three
rotations were impossible under this split even with perfect
matches. The plan required all three. A future transfer test
should first require at least three usable ten-minute intervals
on each target. That is a necessary condition for this rule.
We kept the split, the original scores and the failed decision.

## Which list boundaries were used?

[Clarification, 28 December 2026](../../experiments/gulf-triangle/README.md#clarifications-after-review-28-december-2026).
The original code measured extent from the first to the last
retained mark on the full list, with the portion limits still
enforced. Measuring it again inside each portion instead gives
424, 476 and 559 eligible early blocks and 180, 159 and 33 late.
At 10 ms the leading early AC shift then scores 11 intervals
instead of 12. The leading offsets and failed selection stay
the same. This alternative uses the same marks and encounter.

## Checks and limits

- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
  Marques supplement and SWSS field teams. A, B and C supplied
  48,449, 35,533 and 44,602 rows. Removing repeats left 48,448,
  35,509 and 44,602. Thinning left 48,409, 35,453 and 44,560.
  No source rows included.
- All four schedules were recovered on dense artificial trains
  with every fourth mark missing per tag and extra marks added.
  This does not measure power for sparse copies.
- An automated workflow prepared the plan and analysis. A separate
  implementation reproduced the four controls and all 204 real
  comparisons across centres, portions and widths, including the
  bin counts, block counts, first blocks and median delays.
  A second count using the tenth mark verified the coverage bounds.
- The clock alternatives use the same encounter. Tags, detections
  and [plot distances](measured-companion.md) do not independently
  establish a source. The period includes an airgun experiment.
  Its direct arrival times are unavailable in this table. We cannot
  infer a hardware offset, clock drift, caller, hearing or a response.
  The next check needs separated external timing events with known
  paths, clock logs and recording coverage on each tag.
