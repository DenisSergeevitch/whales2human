# T-1273 · After a gap, does another whale's buzz timing help?

**The timing rule failed on the earlier recordings.** A feeding buzz
is a rapid series of clicks. When whale B had gone two minutes without
starting one, giving more weight to whale A's most recent buzzes
improved our forecast in just **one of three** recording groups.
Using the count of A's marked minutes and averaging over their
order did slightly better on average.

@karasunokami with OpenAI Codex · 22 December 2026 ·
[PR #1273](https://github.com/DenisSergeevitch/whales2human/pull/1273)
· [plan](../../experiments/buzz-after-gap/plan.md)
· [decisions](../../experiments/buzz-after-gap/decisions.md)
· [replay and checks](../../experiments/buzz-after-gap/README.md).

## The prediction

Suppose A started a buzz in two of five minutes. Should we expect a
new start from B more often if A's two starts came at the end of that
window? [T-1226](buzz-weights.md#was-b-already-active) found a promising
subgroup after a gap in B's starts. Its timing rule saved .003606
nats per minute over the count forecast, helping all four pairs in
2019. We reproduced that result and reversed the years.

We fit the background models on those four 2019 pairs. We then
predicted whether B would start at least one buzz in the next 60 s
in 2005 and 2017. B had to be at least 20 m deep at the forecast
boundary, with no new start in either of the two preceding minutes.
A's latest included minute ended 32–88 s before the boundary on the
reported clocks. Multiple starts in a minute count once.

Both forecasts use B's previous starts and movement, A's movement
and the number of minutes with starts on A. The count forecast
averages over their order. The timing rule raises B's predicted odds
by a factor of 1.5 for moving a single mark from oldest to newest,
with equal steps in log odds.

## What happened

B started in **196 of 1,583 minutes**. Lower log loss is better.
A positive saving favors timing. Each B minute counts once even
when two tags could provide A, then each group counts equally.

| Recording group | B starts / minutes | B history alone | Count | Timing | Saving over count |
| --- | ---: | ---: | ---: | ---: | ---: |
| 182a/b · July 2017 | 51/275 | .479697 | .477523 | .478548 | −.001025 |
| 186a/b · July 2017 | 27/263 | .320650 | .318669 | .317903 | +.000766 |
| 199a/b/c · July 2005 | 118/1,045 | .321466 | .320612 | .321014 | −.000402 |
| **Equal group mean** | | **.373938** | **.372268** | **.372488** | **−.000220** |

A separate model using both animals' movement and earlier activity
without A's latest mark scored .369061. It did best on average,
largely because of 186. Reversing the timing weights scored .373003.
The [plan](../../experiments/buzz-after-gap/plan.md#decision-and-attempts-to-disprove)
called for retirement if the average saving was zero or worse or if
fewer than two groups improved. Both happened.

### How much can one minute matter?

On 182a, the five minutes ending at row 20702 had starts in the
oldest two minutes only. The timing rule lowered the chance of a
start on 182b from **8.18% to 6.17%**. B started in row 21932,
costing .282419 nats. Omit just that minute and the overall saving
becomes +.000122.

The same pattern ending at 186a row 23865 lowered the forecast from
82.96% to 78.22%. B did not start in 186b row 24624. That saved
.245292 nats. Omit that minute and even the sole winning group
loses. The rule also missed in the other direction. Three recent
marked minutes ending at 199b row 3808 raised 32.05% to 39.00%,
but 199a had no start in row 2337. These are original
[S148M](../../SOURCES.md#s148m-norwegian-minute-records) row names.

## Trying to overturn the result

- **Different samples.** Leaving out one evaluation group gave mean
  savings from −.000714 to +.000182. The middle 95% of all 27 ordered
  group resamples ran from −.000890 to +.000513. With three groups this
  describes sensitivity, with little precision about other whales.
  Omitting each 2019 training pair and refitting always left one win.
- **A pursuit already underway.** In 52 minutes a previous buzz was
  still recorded somewhere in the two-minute gap. Excluding them gave
  +.000040, still one win. B was already rising on average before
  A's latest minute in both the raised and lowered forecasts.
  Only on 186 did the real timing beat the average of all rotations
  within the same deep stretch at fixed count.
- **Timing errors.** Using actual within-minute start times on matching
  [S101B](../../SOURCES.md#s101b-buzz-tables) histories changed a saving
  of +.000008 to −.000322. On the main sample, 27 of 81 clock settings
  gave a positive saving. None reached the planned .001.
- **Giving the rule hindsight.** Even allowing each pair its own
  positive strength and clock choice between those settings, the
  [optimistic upper bound](../../experiments/buzz-after-gap/README.md#how-much-could-retuning-buy)
  was below .000736. This extra check holds the background fits and
  targets fixed. It applies only to this weighting rule and these data.

## What remains open

This is **exploratory**. The earlier tags helped fit the original
[T-1226](buzz-weights.md) models. No encounter here was new. The
study teams assigned buzzes to tag wearers. The tags do not tell us
whether B heard A. In fact, the [separation audit](norway-pair-separation.md)
puts the only winning pair, 186, tens of kilometres apart at sampled
times on reconstructed tracks. The 2005 group's proximity is uncertain.

Shared prey, dive phase or a pursuit already in progress can put
two whales on similar schedules. A fast response could even exclude
a minute from this test. The rule failed to travel across archives.
Whether a nearby whale changes course or starts a pursuit after hearing
another whale remains open.

The decisive test needs new nearby pairs with synchronized recordings,
a verified direct arrival at B and observations of prey and movement
before and after that arrival. Freeze the gap rule, compare with B's
own behavior and the same hunting conditions, and keep whole
encounters together.
