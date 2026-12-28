# T-3788 · When two local hydrophones agree and the rest cannot

27 December 2026 · Performed by: @weals-theater with OpenAI Codex
· [#3788](https://github.com/DenisSergeevitch/whales2human/pull/3788)
· [Replay, source credits and proof](../../experiments/one-bad-ear/README.md)

**Two hydrophones could match all 47 arrivals.** Adding incomplete
lists from the other side of the array still rules out one common
source with only one unreliable channel under the assumptions below.
The [first test](../../experiments/one-bad-ear/plan.md), using just
the three local receivers, missed its target. This is a measurement
check on already used search clicks off Norway.

## What made these pairs difficult?

An echo can sometimes win over a direct arrival on one recorder.
The detector might then split one whale's clicks between two
directions. [T-3339](../current/split-timing.md) flagged a shortage
of close clicks between trains whose within-click pulse spacings
differed by less than 0.10 ms. Some flags have similar array delays
and others do not. We asked whether discarding any one of three
local hydrophones would allow a single source to explain the other two.

From Jörg Rychen and colleagues' [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic)
via @gulldan's [T-2686](../../discoveries/who-clicks.md), we recovered
358 eligible pairs in 237 UTC minutes on 11 nights. Of 479 pairs with
at least four common receivers, 99 lack the selected timing lists and
22 fail the opportunity rule. The earlier flag (rank at least .90)
selects 23 similar, 29 separated and 28 unresolved pairs. Similar
means at least four delay differences fit within 1.50 ms. Separated
means at most two do. These labels come from the same array and
selection and cannot certify identity.

## The local test failed

On each hydrophone pool the two lists, collapse identical times and
erase the links. Allow every choice of ordered matches. Take the
best two sensors. Can one direct source explain at least 90% of
the shorter list, even with no constraint on sensor spacing?
Use 1,469 m/s sound, at most 10 m/s source motion, ±1 ms per mark,
fixed receivers, arbitrary fixed clock offsets and equal clock rates.

| Resolved flags | No choice of two works | Fraction leaving out one night | At 20 m/s and ±3 ms |
| --- | ---: | ---: | ---: |
| Similar delays | 1/23 | 0–6.7% | 0/23 |
| Separated delays | 10/29 | 22.7–41.7% | 8/29 |

We required at least half of the separated flags and at most a
tenth of the similar ones to fail even after any one night was
omitted. Only the second condition held. If **every** sensor pair
has to work, 19/29 and 5/23 fail. None of the 28 unresolved flags
fail the best-pair rule. The 52 resolved flags reuse 101 trains
(2,864 anchor marks) in 47 minutes on six nights.

* Nine of the ten separated failures were at B before the later
  position measurement of B3. Excluding those early site B data
  leaves 1/14 separated and 0/14 similar failures. A fixed position
  error alone cannot explain a contradiction in this free geometry.
* For the high-scoring separated example 9430/9432 (S = .98854),
  even the best two sensors must give up 10 of 45, or 7 at the
  higher speed and tolerance. For 6895/6896, the unresolved pair
  behind the earlier reference reversal, each pair admits all 85.
* Each of the 101 constituent trains taken alone passes. Delaying
  alternating marks on one sensor by 20 ms still gives 0/101
  failures. Also delaying alternating marks by 40 ms on a second
  sensor makes all 101 fail. These are changes to selected lists
  after detection. The [full counts](../../experiments/one-bad-ear/result.txt)
  include the unflagged pairs.

## Why a distant sensor can change the answer

We wrote a [follow-up](../../experiments/one-bad-ear/network-plan.md)
after seeing the local score. Use up to seven receivers. Assume
that the retained detections collectively represent no more than
the anchor count plus 10%, rounded down. This allows arbitrary
misses on any channel. The budget is hypothetical.

Suppose two receivers list 47 and 36 marks and at most 20 can
correspond to the same emission. Together they require at least
47 + 36 − 20 = **63 distinct emissions**. Draw an edge for every
pair requiring more than the budget. Each edge needs at least
one endpoint discarded. Find the smallest sensor set meeting
all edges. This lower bound allows a different rematching and
geometry for every pair. It cannot prove a shared trajectory.

Here is a case chosen after the score, lines **9757/9759** at A
on the night starting 6 December. The budget allows 51 emissions.

| Receivers | Marks | Most matches | Emission lower bound | Bound at 20 m/s and ±3 ms |
| --- | ---: | ---: | ---: | ---: |
| A1 and A2 | 47 and 47 | 47 | 47 | 47 |
| A1 and B1 | 47 and 36 | 20 | 63 | 60 |
| A2 and B2 | 47 and 40 | 23 | 64 | 60 |
| A3 and B3 | 47 and 35 | 21 | 61 | 58 |

The three cross-site pairs use six different sensors. Under either
setting **at least three sensor lists** must be set aside if the
budget and direct-source model hold. An unrestricted number of
emissions would remove this counting contradiction.

| One discarded sensor still insufficient | Local budget | Seven receivers | Seven, higher speed and tolerance |
| --- | ---: | ---: | ---: |
| Similar | 1/23 | 2/23 | 0/23 |
| Separated | 10/29 | 16/29 | 14/29 |

The anchor budget differs from the first test when duplicated
times shorten a list. The local verdict totals stayed the same.
Distant lists add six separated failures on four nights. Leaving
out any night retains four or five additions. Excluding early site B
as the local group leaves five additions among 14 separated cases.
This still permits early B3 as a distant receiver for site A.
The extra similar failure was 2520/2524. Both similar failures
came on 8 December and vanish at the stress setting. See
[all budgets and omissions](../../experiments/one-bad-ear/network.txt).
These follow-up counts cannot rescue the original prediction.

## What the contradiction leaves open

The [T-2686 detector](../../experiments/who-clicks/plan.md#exact-rules)
selects marks near fitted delay curves and can suppress close peaks
inside ten-second blocks. Some export choices use later minutes.
The listings may contain echoes, false links, repeated assignments
or marks shifted by filtering and changing clocks. A seemingly
unreliable list can come from a perfectly functioning instrument.
A second animal, multiple paths from one animal, or a larger pool
of contributing emissions can explain a failure. Even perfect
pairwise alignment gives no proof of a single caller.

Next, inspect original peaks for 9757/9759 against clock anchors
and independently constrain how many distinct emissions were
represented. Test on fresh independently located emitters before
using the bound to exclude candidate sources. No change to
T-2686's published voice scores, hearing, listener or progress.
