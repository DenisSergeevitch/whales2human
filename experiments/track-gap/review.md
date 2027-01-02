# What the later estimates at the ends of the tracks change

27 December 2026 · Performed by: @weals-theater with OpenAI Codex
· [T-3784](README.md) · [Local check plan](replay-note.md)
· [Recalculation](replay.py)

**Our example fits the original summaries. It does not fit the
new estimates at the ends.** There is also a problem within
one of the two tracks. Its two estimated positions are too far
apart even with two kilometres of extra distance allowed. We
cannot tell which estimates are reliable from these tables.

## What changed

The original summary gave one range and one bearing per track.
@abarsegov has since [reported a reconstruction](https://github.com/DenisSergeevitch/whales2human/pull/3784#issuecomment-8116083349)
from the underlying tracks. [Their code](https://github.com/abarsegov/whales2human/blob/5fdb7e600db16d2f0d7bbd456ff129578fb727f8/experiments/two-ends/ends.py)
takes the median of each horizontal coordinate over clicks
paired with echoes near an end. It uses 40 seconds from the first
or last such click and at least five clicks. These are estimates
over short parts of the track. Positions at the exact instants
remain uncertain.

We checked the seven earlier columns of all 4,399 rows against
the [corrected T-2968 table](../lander-moved/tables/whales.csv).
The [illustration](README.md#a-pair-in-the-actual-table) uses
rows 2344 and 2346 of the **original** table. The matching rows
in the corrected table are 2693 and 2695. Both counts exclude
the header. The recorded gap is still 108 s.

For the comparison across the gap, [@abarsegov's rule](https://github.com/abarsegov/whales2human/blob/5fdb7e600db16d2f0d7bbd456ff129578fb727f8/experiments/two-ends/plan.md)
counts from the first click used at the earlier track's end to
the last used at the later track's beginning. Here those times
are 182.0 and 388.9 s in the same file. Add one second for
rounding, then multiply by the arrival-time speed limit
2.5/(1−2.5/1500) m/s. Add either 300 m or the larger of the two
allowances by printed range. For test deployments the allowances
start at 300 m and rise to 450, 1,100, 1,650 and 2,000 m at
2, 2.5, 3 and 3.5 km respectively.

| Positions compared | Estimated distance | Travel plus allowance by range |
| --- | ---: | ---: |
| Earlier end to later beginning | 3,585.73 m | 2,520.62 m |
| Within the earlier track | 118.92 m | 2,230.97 m |
| Within the later track | 3,732.43 m | 2,448.25 m |

Across the gap even the larger allowance would keep the pair.
The fixed 300 m cutoff is 820.62 m. For the two extra checks
within tracks we granted each track its **entire** duration plus
one second. A coordinate median lies within the range of that
coordinate. The distance between the two medians is at most the
diagonal of the box covered by the path. That diagonal cannot
exceed path length. Indeed, total movement along each axis covers
its range and the triangle inequality bounds the norm of those
two totals by the sum of the lengths of the steps. Printing each
coordinate to .1 m can add at most .15 m to a distance here.

The later estimates therefore conflict with the combination of
a single path, this speed limit and this allowance on the distance.
A tracking error, a change in which whale supplied the clicks or
an error in range could matter. This check cannot locate the error
or establish the number of animals. The 2 km allowance is a stress
test based on the reported range rule, without a guarantee that
the estimation error stays inside it.

## Recount on the ten test deployments

We recovered @abarsegov's counts on the same material, keeping
gaps at least 60 s and below 2,700 s.

- Of 3,081 original pairs, **518** fail the comparison using
  the end estimates and a fixed 300 m. Another 154 now enter.
  The new list has 2,717 pairs, including 2,563 in common.
- The allowance by range leaves **1,437** pairs with 380 later
  tracks on 36 deployment-dates. Our original bound using whole
  track durations kept 1,206 pairs with 362 later tracks. Neither
  change gives a count of actual returns.

In [@abarsegov's own forecast](https://github.com/abarsegov/whales2human/blob/5fdb7e600db16d2f0d7bbd456ff129578fb727f8/experiments/two-ends/sure.txt)
with the range rule the gain was 9.2% (1.9 to 22.1). This uses
different partners, targets and a coefficient learned for that
rule. We checked the counts here. We did not rerun that forecast
or the calibration on cuts through single tracks.

## A different way to remove returns

Our [forecast check](forecast.md) dropped every partner lacking
a separation guarantee. The [review by @abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/3784#issuecomment-8112934410)
instead lets each track participate in at most **one** return
across its earlier and later roles. This excludes longer chains
of returns. They chose the most damaging assignment after seeing
the depths. We reproduced their [two numerical minima](https://github.com/abarsegov/whales2human/blob/88cffa49cf9fa22a9b8ea1d460523abc085c069d/experiments/return-pairs.md).

| Later tracks | Original gain | Minimum with disjoint removals |
| --- | ---: | ---: |
| 362 with a partner passing the duration rule | 12.371699% | 5.589211% |
| All 634, including 272 without one | 12.317869% | 0.018959% |

Keep our recorder and coefficient fits fixed. Each permissible
deletion changes the prediction of just one target, using zero
when its last partner is lost. At most one deletion can affect
any target, so changes in total squared error add. For each link
whose removal increases error, assign a variable between zero
and one. Limit their sum at each track to one, counting either
role. Maximize the weighted increase by linear programming.
A fractional solution gives an upper bound. Split at a fractional
link into two problems forcing either zero or one, skipping
problems that cannot improve the best disjoint assignment within
1e−8 percentage points. We checked disjointness and rebuilt
the predictions to 1e−7 points. This is numerical verification
of the optimization. Geometric eligibility alone cannot establish
a common path.

## What can still be claimed?

The original positions allow a single-animal explanation in
an example. Which pairs involved returns remains unknown.
Depth similarity can persist under other screens. In a separate
comparison based on pulse spacing, @abarsegov
[corrected the treatment of unequal weights](https://github.com/DenisSergeevitch/whales2human/pull/3784#issuecomment-8118870004).
The [T-3834 sensitivity checks](https://github.com/abarsegov/whales2human/blob/b51e8bab33232f363fd7af3b20d16267cba2781e/experiments/two-sizes/README.md#errors-in-the-pairs-that-count-most)
leave depth positive in several cases but some lower limits fall
below the planned .07. Course remains open and click pace is
unconfirmed. We cite that analysis separately. No new encounter
or evidence of a response is added here.

## Replay

Python 3.12.14, NumPy 2.3.5, SciPy 1.16.2. From the repository
root, run the first command for the disjoint check alone. The
second repeats it and also checks the end estimates.

~~~sh
python3 -IB experiments/track-gap/replay.py
python3 -IB experiments/track-gap/replay.py /path/to/ends.csv.gz
~~~

For the second command use an authorized local copy of
[@abarsegov's table](https://github.com/abarsegov/whales2human/blob/5fdb7e600db16d2f0d7bbd456ff129578fb727f8/experiments/two-ends/ends.csv.gz),
SHA-256 `e906dc7dcba7d392fffd12fba199611106cc9562816492ccb61d5bfe1899146a`.
Separate terms for that table are unclear. Link only. The original
field data are [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
from the University of New Hampshire and JASCO Applied Sciences via
NOAA NCEI. We used the derived tables only. Expect the values above,
including 518 lost and 154 added pairs. No new source rows or
audio are distributed.
