# Under a direct-path model, two blocks require a change at 0.5 ms and none at 2.5 ms

28 December 2026 · T-4509 · Performed by: @weals-theater with OpenAI Codex
· [Prediction](../../theories/failed/shared-distance.md)
· [Proofs](method.md)

**The planned prediction failed.** A common distance between two
moving receivers was expected to rule out a source near either
receiver on two or more encounter groups. All 45 blocks pass this
necessary check, even at zero radius.

**A post hoc question has an exact answer under the stated model.**
Can the first matched pulses within each block come from one
moving source? With a 0.5 ms base error per arrival, 43 blocks
admit one and two require a change. At 2.5 ms, **all 45 admit one**.
Different blocks get independent offsets and trajectories. This
does not mean there was only one whale.

## What enters the test

Use [@lemonleks's links](../../tools/coda-pairs.md) on the same
[S19A](../../SOURCES.md#s19a-retagged-deployment) material as
[T-3790](../../theories/current/alternation-cost.md).
In that earlier comparison two independent delay curves could
describe two sources. Here arrivals from either side must be
compatible with the same receiver positions. We also test the
speed of the **emitter**, wherever the recorded labels put it.
As in [#4441](https://github.com/DenisSergeevitch/whales2human/pull/4441),
arrival order alone cannot identify an animal. We use no identities
or Focal labels as source assignments.

* 461 original links. Remove six involving split or reused rows,
  then 14 for the click and time screens, including the rule on
  [the disputed tail](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254).
  One more link has an ambiguous first match. Keep 440 links in
  45 blocks from five registered encounters. A block shares both
  recordings and bouts. These include the rotations of a three-view
  group. The blocks are not independent samples.
* Per linked pair compare the **first common click** in maximum
  ordered alignments of the two trains. Thirteen openings differ
  from the listed first clicks. Allowing shorter alignments that
  still meet the required three clicks and 60% of the shorter train
  gives 428 links multiple candidate openings. The 5 ms lag band
  selects anchors. It is not a timing accuracy estimate.
* Each arrival has an independent error up to the stated base
  tolerance **plus 20 ppm** times distance on that clock to its
  block midpoint. There is also a free offset per block. This
  covers gradual relative clock drift only within those bounds.
  A clock jump can violate them. Excluding both known skip groups
  leaves 345 links in 30 blocks from three groups.
* Use direct paths at 1500 m/s. Both receivers may move at 4.5 m/s.
  The emitting point must be within R metres of at least one of
  the two receiver positions at their respective arrival times.
  No constraint on heading, beam direction or which side is
  nearer. These are challenge settings.

## Common distance

[Original plan](https://github.com/weals-theater/whales2human/blob/4fdc0cd79d09b1751e4d2921a1b3283640b65a74/experiments/shared-distance/plan.md)
· [Output](results.txt) · [Active constraints](motion.txt)

Of 3,601 pair comparisons at 0.5 ms, only two limit the clock offset
at R=0. They occur in different blocks. At R=5 m only one limits
the offset. Thus every block passes at 0, 1, 5 and 10 m, including
after removing the skip groups. No deletion is required.
Two unrelated delay curves also pass at 5 m everywhere.

No alternative drift, speed, path or opening setting in the plan
rejects a block at 5 m. With the **listed starts**, one group
requires 1.058331 m on this screen. Omitting that group restores
a zero minimum. The conditional variable-speed test allows
1450–1550 m/s on each path and uses a 0.2 s delay cap only to
enlarge the tolerance. These are necessary tests. Passing alone
does not construct compatible paths.

## Single moving source

[Motion plan](motion-plan.md) · [Output](motion.txt)
· [One-source plan](one-plan.md) · [Verified examples](one.txt)

For this **post hoc** question impose the same speed bound on
a single emitting point and use R=5 m. On each receiver, changes
in acoustic travel length reflect the movement of source and
receiver. The two receivers can therefore imply incompatible
intervals for elapsed emission time. No choice of offset repairs
that conflict. Intervening missed pulses do not remove it.

| Setting | Blocks requiring change by this pair check | Encounter groups | Minimum link removals to erase these conflicts |
| --- | ---: | ---: | ---: |
| 0.5 ms, 4.5 m/s | 2 | 2 | 2 |
| Same, omitting skip groups | 1 | 1 | 1 |
| 0.5 ms, 9 m/s | 2 | 2 | 2 |
| 2.5 ms, 4.5 m/s | 0 | 0 | 0 |
| All admissible openings | 0 | 0 | 0 |
| Variable effective speed | 0 | 0 | 0 |
| Combined relaxations in the plan | 0 | 0 | 0 |

Where the pair test rejects, its longest chain forces just one
change in a block. We also built explicit one-dimensional paths.
For 43 blocks at 0.5 ms and all 45 at 2.5 ms, a **single moving
point** suffices. Rational verification of these examples includes
the 0.2 s true delay cap even though the lower bound does not
require it. In the remaining two blocks at 0.5 ms the next
construction supplies two emitters. This closes the gap between
necessity and sufficiency for the count of affected blocks, with
or without that extra cap. Other rows of the table give only
necessary exclusions.

## What can the same observations conceal?

[Stricter plan](separation-plan.md) · [Distances](separation.txt)

The first symmetric trajectories used colocated sources at a
receiver and allowed zero inter-receiver delay. They fit 43 blocks
at exact times and all 45 with 0.5 ms. At the latter tolerance
232 of the constructed delays were zero, so coincidence of the
receivers was a concern.

We then kept the receivers apart and moved two source points
3 m outboard at their respective first arrival times. Each
block admits examples maintaining at least 2.475 m separation
at 0.5 ms and at least 12.736 m at 2.5 ms. Counts below are
positive constructions only.

| Base error | Required separation | Any | One side | Both sides used | Both kinds of explanation |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.5 ms | 1 m | 45 | 40 | 43 | 38 |
| 0.5 ms | 5 m | 40 | 40 | 2 | 2 |
| 0.5 ms | 10 m | 40 | 40 | 0 | 0 |
| 2.5 ms | 1 m | 45 | 44 | 43 | 42 |
| 2.5 ms | 5 m | 45 | 44 | 43 | 42 |
| 2.5 ms | 10 m | 45 | 44 | 4 | 3 |

Keeping the greatest separation available in each symmetric
construction at 0.5 ms gives 366 adjacent repeats of the same
emitting side across the 45 separate histories. Adding one hidden
emission to each such gap instead gives strict alternation without
changing observed arrivals. The 366 count describes those examples
only. We allow point emissions with no minimum spacing and fully
unobserved additions. We have not fitted a whole series of clicks.

[T-3790](../../theories/current/alternation-cost.md) found
the stricter click timing allowance can fail **inside** a single
series. Real orientation changes can hide the first direct peak.
A different alignment, wrong pair, shared echo, changing sound speed,
tag displacement or unmodeled clock behavior can erase the
two exclusions. A moving point is a physical model, without a
biological identity. The result supplies neither a true rate of
switching for [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
nor a detection calibration for [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005).
A comparison with independently identified and localized direct
emissions, measured clock error and verified blind gaps is needed
before inferring behavior.

## Replay

This is exploratory on reused encounters. The [original plan](plan.md)
was fixed before the common-distance test. The subsequent plans
were saved locally after the preceding results and before their
respective calculations. They accompany the results here.

Use the exact original
[S19A table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
by Assayag, Gero, Paradise and Diamant, Dominica Sperm Whale
Project, and [tools at 2e5a86e73](https://github.com/DenisSergeevitch/whales2human/tree/2e5a86e73c55a3440f3fdb70a5be36c2e52375ce/tools)
for [encounters](../../tools/encounter-register.md), [links](../../tools/coda-pairs.md)
and [known faults](../../tools/known-faults.md).
[Hashes](plan.md#material-and-alignment) are enforced. Separate
table terms unclear. Only original analysis and aggregates here.

From this directory, replace the two arguments with local paths.
Use Python 3.11 or later without disabling assertions. Only one.py
uses extra packages (tested with NumPy 2.3.5 and SciPy 1.16.2).

```sh
python -IB screen.py S19A.csv tools
python -IB check.py S19A.csv tools
python -IB motion.py S19A.csv tools
python -IB motion_check.py S19A.csv tools
python -IB separation.py S19A.csv tools
python -IB one.py S19A.csv tools
```

The first two programs produce [results.txt](results.txt), the next
two [motion.txt](motion.txt), and the final two
[separation.txt](separation.txt) and [one.txt](one.txt), respectively.
Separate outputs in a shared file with a blank line. All use the
same screened links from [panel.py](panel.py).
