# T-1226 · How much does a recent feeding buzz tell us about the next whale?

**A small gain survived the clock shifts. It fell short of the planned
minimum.** Giving recent bursts of rapid feeding clicks more weight
improved the forecast of a new buzz on another whale's tag on three
of four Norwegian pairs. Even choosing the five timing weights after
seeing the answers could not secure the required gain across all the
clock settings we tested.

@SeiOkami with OpenAI Codex · 22 December 2026 · [#1226](https://github.com/DenisSergeevitch/whales2human/pull/1226)
· [plan](../../experiments/buzz-weights/plan.md)
· [decisions](../../experiments/buzz-weights/decisions.md)
· [replay and proof](../../experiments/buzz-weights/README.md). Exploratory.
All encounters were studied before.

## What changes when a buzz is more recent?

Imagine two five-minute stretches on whale A. Each has three minutes
with a buzz start. In one, those minutes come first. In the other,
they come last. We predicted that B would be more likely
to start a buzz soon after the second pattern. Shared hunting
conditions could also put both whales on the same schedule.

At a minute boundary with B at least 20 m deep, forecast at least
one marked B start in the next 60 seconds. A's latest included minute
ended 35–85 seconds earlier on the recorded clocks. A zero allows
ongoing clicks. Several starts within a minute count once.

Start with [T-1180's count forecast](../current/buzz-order.md).
It uses B's earlier starts, strokes, depth and movement, and accounts
for A's movement and number of marked minutes while averaging over
their order. Keep that probability as the comparison. In the new
forecast moving one mark from oldest to newest multiplies B's odds
by 1.5, with equal steps in log odds. [T-613](buzz-order.md) compared
two minutes. [T-95](buzz-recency.md) required improvement on every
pair with a ten-minute history. [#1208](https://github.com/DenisSergeevitch/whales2human/pull/1208)
studied placement within dives using the earlier forecasts.

## What the rule got right and wrong

Mean log loss in nats per minute, lower is better. Both directions
stay together. A mixed history has both marked and unmarked minutes.

| 2019 pair, overlap begins | B starts / minutes | Mixed | B alone | Count | More weight on recent | Saving |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 241a/b · Aug 29 | 533/1,288 | 677 | .541375 | .536201 | .534568 | +.001633 |
| 244a/245a · Sep 2 | 121/471 | 201 | .444464 | .446246 | .446080 | +.000165 |
| 255b/c · Sep 12 | 314/727 | 187 | .406347 | .409292 | .407292 | +.002000 |
| 259a/b · Sep 16 | 204/385 | 252 | .504814 | .504478 | .504858 | −.000379 |
| **Equal pair scores** | **1,172/2,871** | **1,317** | **.474250** | **.474054** | **.473199** | **+.000855** |

The parent model using both histories scored .480751. Reversing
the five flags scored .477073. The new rule beat count 560 times,
tied 1,804 and lost 507. It beat B alone on only **one** pair.
Leaving out the largest pair (241) reduced the gain over count
to .000596. Across single omissions it ranged from .000473 to
.001266. The middle 95% of 256 ordered four-pair resamples ran
from −.000107 to +.001817. Four reused groups give little precision.

Two misses on 241, with source row names and newest minute first.

- A = 241a row 28079 ended a history of `11100`. Raising B's
  probability from 70.1% to 76.1% hurt. No start on 241b row 29419.
- A = 241a row 28600 ended `00111`. The forecast fell from 16.5%
  to 12.7%. B started on 241b row 29940.

## Could we have chosen better weights?

We required a saving of at least .001 nats over count in every
combination of moving one clock per pair by −15, 0 or +15 seconds.
These are sensitivity checks. We have no measured distribution of
clock errors. The forecast helped in **81/81** settings but reached
.001 in **6/81**. The range was .000626 to .001017.

Even with hindsight, the best worst-case saving was about .000860
when recent marks must weigh at least as much as earlier ones.
Allowing **any order** raised it to .000885. The [upper bound](../../experiments/buzz-weights/README.md#why-a-different-weight-cannot-close-the-gap)
covers common additive weights that preserve the count component
and change odds at most threefold when moving one mark. It leaves
different baselines, interactions and other magnitudes open. The
limit depends on these encounters. Drop 244a/245a and the flexible
family can reach .001227 in hindsight.

## Was B already active?

With a start in A's latest minute, B started in 467/955 target
minutes (48.9%), against 705/1,916 (36.8%) without one. In the last
complete B minute **before A's latest minute began**, the same split
was 470/955 (49.2%) against 687/1,916 (35.9%). Much of the raw
difference was visible before that mark.

The planned restriction to two preceding B minutes with no starts
gave gains on all four pairs. **Post hoc**, we challenged this
subgroup on the same data. The .003606 average saving over count
on reported clocks stayed above .001 across settings (.001502 to
.003613). In the other 1,588 minutes, with 993 B starts, the nominal
saving was −.001144. A gap in starts does not rule out a pursuit
underway. It can also exclude a fast response before the decision.

Could we move the timing adjustment to another qualifying minute
of the same deep stretch, keeping B and the five-minute A count
fixed? Average loss over all cyclic moves including zero. Positive
figures favor the original timing. Only 452 of 1,283 adjustments
could change in this comparison.

| Pair | B starts after gap | Saving vs count | Can vary | Saving vs rotations | Omit one B stretch, range vs rotations |
| --- | ---: | ---: | ---: | ---: | ---: |
| 241 | 95/540 | +.000907 | 213 | −.000574 | −.001064 to +.000243 |
| 245 | 31/285 | +.002168 | 113 | +.000883 | −.000026 to +.001651 |
| 255 | 27/340 | +.004637 | 80 | +.000898 | +.000435 to +.001753 |
| 259 | 26/118 | +.006713 | 46 | +.003398 | +.001703 to +.005839 |

After a gap, B started on 45/213 raised forecasts, 24/202 lowered
and 110/868 unchanged. Lowering contributed .001932 of the gain,
raising .001675 (rounded separately). For example, lowering 16.5%
to 12.7% after 255b row 42196 missed a start at 255c row 43206.

Actual timing beat rotations by .001151 on average but **lost on
241**, the pair with the [strongest evidence of proximity](norway-pair-separation.md).
Moving 241a 15 seconds earlier also turned this pair's gain after
a gap into a loss of .003806 against count. The subgroup deserves
a new test. It cannot rescue the original prediction.

[T-1273](buzz-after-gap.md) reproduced the four gains, then trained on
2019 and tested the gap rule on the earlier tags. Only one of three
groups improved. This reverse comparison reuses the same encounters.

## What would settle it?

[Isojunno and the field teams](../../SOURCES.md#s148m-norwegian-minute-records)
and [Wensveen and the 3S crews](../../SOURCES.md#s160w-norway-2019-paired-tags)
supplied tag records and wearer annotations. The minute tables cannot
establish that B heard A. Common prey or dive phase could produce
these associations. On new nearby pairs, measure direct arrivals
on synchronized tags and track prey and ongoing pursuits. Freeze the
two-minute gap before scoring and compare the same rule against B
alone, count and within-dive rotations.
