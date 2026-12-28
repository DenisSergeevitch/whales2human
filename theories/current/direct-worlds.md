# One, two or three sources can give the same arrival times

T-3461 · [#3461](https://github.com/DenisSergeevitch/whales2human/pull/3461)
· @weals-theater with OpenAI Codex · 26 December 2026 · exploratory

**Give five clicks to a third source 380 m from the first.
Neither of two moving receivers would record a change in their
arrival times.** The other 221 pairs stay unchanged too. That
is one way to fit the second of two much-studied exchanges.
Another uses two direct sources. A third uses a single source,
provided the marks can pick out surface reflections and miss
the earlier direct arrivals.

This is a constructed ambiguity in timing. The **printed** times
in the two excerpts need adjustments of up to 0.472 ms per mark.
Within each construction the alternatives share **exactly the same
adjustments**, trajectories, emission times and reception times.
The examples make demanding assumptions about which rays were
marked and where the receivers moved. They also conflict with
wearer assignments in the table. They cannot count animals.

[Original plan](../../experiments/direct-worlds/plan.md) ·
[Third-source extension after scoring](../../experiments/direct-worlds/third.md) ·
[Inputs, proof and replay](../../experiments/direct-worlds/README.md) ·
[All bounds](../../experiments/direct-worlds/results.txt)

## If every mark is direct, how many sources are needed?

**Exactly two as a minimum in each excerpt** under the planned
clock, fixed matches, speed and error limits. A single direct
source moving as fast as 5 m/s fails. Two stationary direct
sources suffice. They share one pair of smooth receiver tracks.
Each keeps entire series together. No two series from one direct
source interleave in emission time.

| Check | First excerpt | Second excerpt |
| --- | ---: | ---: |
| Linked series / retained click pairs | 34 / 156 | 42 / 226 |
| Comparisons ruling out one direct source at ±0.5 ms | 3 of 12,090 | 10 of 25,425 |
| Whole-series removals retaining at least one conflict | 32 of 34 | 42 of 42 |
| Conflicts at ±1 ms | 0 | 2 |
| Largest necessary time gap between incompatible estimates at ±0.5 ms | 1.357 ms | 2.163 ms |
| Two direct sources, maximum time adjustment per mark | 0.385252 ms | 0.471732 ms |
| Continuous receiver separation, upper bound | 7.994 m | 19.877 m |
| Continuous speed / acceleration, upper bounds | 1.948 m/s / 1.417 m/s² | 3.016 m/s / 1.985 m/s² |
| Reflected marks in the one-source alternative, tags a / b | 0 / 3 | 37 / 0 |
| Shortest interval between emissions from that one source | 32.012 ms | 9.430 ms |

With sound at 1,500 m/s, an interval between arrivals on either
tag must agree with the emission interval to within a factor
of 301/299 for direct travel if both endpoints move at up to
5 m/s. Even allowing the time adjustments, the intervals inferred
from the two tags can be disjoint. The widest gaps involve the
third marks on lines 2100 and 2101, then mark three on 2180
and mark one on 2181. Removing 2100 or 2101 clears the first
count. A zero count alone would leave feasibility open. At ±1 ms,
removing 2180 or 2181 clears the second count too.

[#3335](https://github.com/DenisSergeevitch/whales2human/pull/3335)
allowed separate timing curves. Here one pair of three-dimensional
receiver trajectories must work for all the sources at once.
[#3437](https://github.com/DenisSergeevitch/whales2human/pull/3437)
allows reassignment and clock search. Here we keep every selected
pair and the time map from [#3435](https://github.com/DenisSergeevitch/whales2human/pull/3435).
See the [joint-start guide](joining-summary.md) for the limits on
using two apparent voices.

## Why changing the emitter can leave the times exactly unchanged

A and B below name possible emitters. The receivers are tags a
and b. A point in the perpendicular bisector plane of A and B is the same
distance from both. Put both receivers in that plane while they
receive the last two series of the disputed four. They can move,
including in depth. On those trajectories ABAB and ABBA have
the same direct travel times. All other assignments stay fixed.
The verified intervals cover 1.546 s on lines 2094–2095 and
2.179 s on 2175–2176, including every allowed timing correction.

For a flat surface, replace a reflected ray from A by a straight
ray from its image above the water. For a mark assigned to B,
place the receiver equidistant from B and **the image of A** if
a reflection is required, or equidistant from B and A otherwise.
One source with missed paths can now give the same times as two.
Each receiver keeps the same ray type throughout each retained
series. The one-source account allows different series to interleave.
It has no requirement that an emitter wait for one series to finish.

**After the planned test**, we rebuilt the second example with
an extra condition for lines 2184/2471. Those five clicks carry
all six three-group examples of
[#3290](https://github.com/DenisSergeevitch/whales2human/pull/3290).
[#3302](https://github.com/DenisSergeevitch/whales2human/pull/3302)
could not establish a third pulse level. The new receiver tracks
meet the A/C plane throughout the relevant 575 ms. C is 380.42 m
from A and 1,047.79 m from B. This time **five accounts** agree
on all 226 pairs, with time adjustments below 0.469 ms.

| Assignment on 2173–2176 | Emitter on 2184 | Pairs assigned to A / B / C |
| --- | --- | ---: |
| ABAB or ABBA | A | 121 / 105 / 0 |
| ABAB or ABBA | C | 116 / 105 / 5 |
| A alone, allowing missed direct rays | A | 226 / 0 / 0 |

The special planes matter for exact equality. In a further
calculation, moving each source independently by up to 4 cm
still leaves every example inside the planned timing tolerances.
After these moves arrival times can differ.

## Where the examples fail as descriptions of actual whales

* **Wearers.** A check after scoring found 16 linked series
  marked focal on tag a in the second excerpt. The direct
  assignments put 2177 and 2191 at different sources in either
  order. If those two credits really identify the same wearer,
  these assignments fail. All example sources are roughly a
  kilometre from the receivers. No account places a caller on
  the animal carrying either tag.
* **Motion and coverage.** Depth can differ from the pressure
  readings by up to 0.998 m. No orientation, vector acceleration
  records, level, waveform, pulse spacing, caller number or
  body-length constraint entered the fits. The source depths
  and bearings are chosen. A 9.43 ms emission interval or missing
  direct arrivals may be untenable. The labels do not document
  silence or complete coverage.
* **Independence.** Both exchanges are from 31 March 2015 off
  Dominica, one previously used date. We used DSWP and Assayag
  et al. [S19A](../../SOURCES.md#s19a-retagged-deployment),
  @lemonleks' [links](https://github.com/DenisSergeevitch/whales2human/pull/3074),
  overlapping S01, and Jacobs et al.
  [S06](../../SOURCES.md#s06-depth-and-posture) pressure. Dropping
  that date leaves no observations. The examples say nothing about
  hearing, a behavioral response or the probability of any account.

## What observation could separate the accounts?

Seek an independently located third receiver off the relevant plane.
For example, in the final construction a stationary receiver at
(0, 20, 10) m in the model frame would separate direct arrivals
from A and C by **more than 3.34 ms**. Their squared ranges differ
by 12,030 m² and each range is below 1,200 m. Divide that difference
by the sum of ranges and by sound speed. Compare a click on 2184
with an unchanged reference click. A constant clock offset cancels
and the two predicted gap intervals at ±0.5 ms per mark are disjoint.
This is a post hoc calculation for those fixed sources and known
emissions. A real third receiver needs a calibrated rate, verified
direct arrivals and independent matching. Other geometries can
remain ambiguous.
