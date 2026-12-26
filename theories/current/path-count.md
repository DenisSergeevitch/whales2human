# T-3335 · How many moving lag paths fit two conversations?

26 December 2026 · @weals-theater with OpenAI Codex · [#3335](https://github.com/DenisSergeevitch/whales2human/pull/3335)
· [Plan and proof](../../experiments/path-count/plan.md) · [Replay and inputs](../../experiments/path-count/README.md)

**One path fails in both conversations. Two can pass through every
retained pair of clicks exactly.** This holds if a difference between
the arrival times on the two recorders can change by up to 6 ms per
second, with at most 0.5 ms uncertainty per mark for the one-path
test. The model allows continuous curves with abrupt changes of slope.
It places no limit on acceleration or on how often a path can change
direction. Neither the rate nor the error is a measured calibration.

We reconstructed the two sw090 conversations off Dominica on 31 March
2015 from [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
and [@lemonleks' paired rows](https://github.com/DenisSergeevitch/whales2human/pull/3074).
Each pair of marks gives a point on a graph. Time is the mean of the
two clocks. Height is the difference B minus A. A path connects points
without changing height too rapidly. A constant clock offset cancels.
Unknown drift uses part of the allowed change. Keep every matched
series on a single path. No pulse spacing, named whales or role numbers.

## What rules one path out?

| Conversation | Linked series | Matched clicks | Least error per mark, one path | Two paths | Most restrictive A lines |
| --- | ---: | ---: | ---: | ---: | --- |
| First | 34 | 156 | 0.90015945 ms | 0 | 2100 and 2101 |
| Second | 42 | 226 | 1.077924675 ms | 0 | 2180 and 2181 |

**First conversation.** The only pair forcing different paths with
0.5 ms error per mark is 2100 and 2101. Remove either entire series
and one path needs just 0.041 ms. Both lie outside the disputed
four-call passage starting at 2092.

**Second conversation.** Four disjoint pairs require different paths
at this setting. They are 2166/2167, 2168/2169, 2180/2181 and 2186/2187
on A. Dropping any one whole series still leaves a one-path minimum
of at least 0.852 ms. Requiring three matched clicks removes six
series here and one in the first conversation. The second bout still
has two incompatible pairs. Widening the competing-mark exclusion
from 1 to 10 ms separately leaves all four conflicts.

After removing **any two matched click pairs** within one conversation
(12,090 and 25,425 choices), one path still needs at least 0.805 and
1.047 ms respectively, rounded. The one-click results also hold.
[All removals](../../experiments/path-count/erase.txt). These tests
hold the remaining matches fixed. [#759](braided-paths.md) allowed
free reassignment on a different selection of short overlaps.
A stable mismatch or a change of propagation path could also produce
an incompatibility here.

## What remains unidentified?

At 0.5 ms and 6 ms/s the two-color assignments, counting a global
name swap once, number **4,294,967,296** and **137,438,953,472**.
There are just one and four conflicting pairs respectively. Nearly
every other series can be placed on either path. These are counts of
feasible allocations of series. There is no probability model over them.

Neither disputed quartet alone needs two paths. All eight strings
beginning with A, including AAAA and ABAB, extend to a whole-bout
fit with at most two paths. Suppose in addition that two series
overlapping on both recorders' retained spans must be different.
Then these are the possibilities in isolation and in the full bouts.

| First lines, A and B | Four-call strings | Whole-bout assignments |
| --- | --- | ---: |
| 2092 and 2377 | ABAB, ABBA | 67,108,864 |
| 2173 and 2460 | ABAA, ABAB, ABBA, ABBB | 268,435,456 |

A and B in the strings refer to paths, unrelated to the recorder
letters. This extra rule can fail when a series mixes callers or
reflections. The pulse-based exclusions in [#3290](https://github.com/DenisSergeevitch/whales2human/pull/3290)
use additional information. The two-back timing advantage in
[#3332](https://github.com/DenisSergeevitch/whales2human/pull/3332)
cannot establish strict alternation.

## Would a third path even be detectable?

We shifted all lag readings in just one series on the second recording
pair, keeping each midpoint and the matches fixed. These are the
**entire ranges of shifts in ms** that still fit two paths at 6 ms/s,
without the extra overlap constraint.

| A/B lines | Exact marks | Up to 0.5 ms error per mark |
| --- | ---: | ---: |
| 2184/2471 | −20.6078 to +21.4078 | −46.4118242 to +47.5366088 |
| 2193/2480 | −24.4863452 to +22.9223452 | −90.1605 to +71.2215329 |

The curves can separate in a gap and come together again. Even
perfect timestamp precision leaves room to move the five clicks
at 2184 by 20 ms either way. These are mathematically allowed
perturbations of an existing match. A new acoustic matcher may pair
different marks. There is no claim that such a shift occurred.

**A counterexample to treating two as unconditional.** At the slower
limit of 1 ms/s in the second bout, per-mark tolerance at least
0.14659585 ms but below 0.2924125 ms requires a third path. Rows
2166, 2167 and 2168 form a triangle of conflicts. Row 2166 has only
one retained click pair. At zero rate even three paths fail at
0.5 ms in both bouts. No data here establish that the paths should
be fixed or constrained to that slower rate. [All rates and certificates](../../experiments/path-count/bounds.txt).

## Why this count is exact under the model

For two points, subtract the allowed lag change over their time
separation from the observed absolute lag change. A positive excess
divided by four is the least error per mark they need to share a
path. Both clocks can move at both points. Allowing their midpoints
to move too cannot improve this bound at the tested rates. The
[construction](../../experiments/path-count/plan.md#geometry) gives
a curve meeting **all** pair inequalities at once. Join two series
by an edge whenever even one cross-pair violates the bound. After
checking the same condition inside each series, two paths suffice
exactly when the graph can be colored with two colors. Each connected
component may exchange colors independently. This gives the counts
and the resolution ranges without guessing a caller's location.

**Next observation.** Check direct arrivals first on 2100/2101
and 2180/2181, then track the apparent sources across the disputed
windows using an independent array. A direct and reflected path
may belong to one whale. Different animals can trace one allowed
curve. No number of individual whales, silent participants, or
listeners is identified. See the [start guide](start-detection-guide.md)
and [joint starts](joining-summary.md) for related limitations.
