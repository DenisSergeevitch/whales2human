# When two hunting tracks now move in opposite directions, who turned first?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory test
following [T-2331](../../discoveries/neighbour-forecast.md) at Blake
Escarpment. [#5569](../../theories/failed/vertical-distance.md)
tested how *far* B moves. [#5065](../../discoveries/depth-order.md)
tested when A's depth matters. Here **both comparisons already have
A moving the opposite way from B**. If a turn by A predicts B following
it, the chance B next reverses should be higher when A only just turned
than when A has been moving against B throughout. If B simply slows
as it approaches a preferred depth, its own earlier motion and the
present depths of both might do as well.

I read those results, [#1789](../../theories/current/depth-refresh.md),
the [movement](../../theories/current/listener-summary.md) and
[shared behaviour](../../theories/current/together-summary.md) guides,
the parent programs and the input headers. No new recording or independent
test of whales. Each source is an acoustic track from ordinary clicks,
identified locally by direction on one array. This tests turn order
in the fitted tracks. Their [depth estimates](../adeon/vertical.py) use
surface echoes and range smoothing over the track, including later sound.
Neither reception by B nor a distinct whale is guaranteed.

## Inputs and opportunities

Use the four files in [#5065's SHA-256 list](../depth-order/inputs.sha256)
at `01ee382e385c68af7281b6ad3f9916368c184726`. S2576, SADEON,
SADEONP. Fit only 2018–19. Evaluate 2017–18 and 2019–20 separately
and together. These seasons, alternate analyses and animal flags all
use previously examined recordings. Reject any common date between
seasons, counting UTC dates touched by [file start, file start+30 min).
Do not join tracks between files.

- Reconstruct the strict [#5569 rows](../vertical-distance/plan.md).
  Keep minutes 0 through 29 with a depth. Exclude days flagged other
  in kinds.csv by three-letter site, recorder number and UTC file
  start day. Stop on duplicate file-track-minute or missing rate for
  retained rows. Usual depth U is the mean of within-file track means
  at this site and recorder in this season over earlier file starts
  in [start−720 h,start), with at least five earlier tracks.
- At the beginning of minute m, require U and two different tracks
  with depth in m−2 and m−1 at ranges ≤3,500 m and separated by ≥15°
  shortest bearing difference in each. For scoring require depth on B
  in both m+1 and m+2, no range cut there. Stop unless this gives
  391 training and 626 plus 470 evaluation ordered comparisons.
- For this test also require m−3 on both at those ranges and bearing
  separation. Depth is positive down. Calculate changes to the printed
  tenth of a metre. Define older and latest steps as m−2 less m−3,
  and m−1 less m−2. Require both B steps strictly in the same direction,
  A's latest strictly opposite, and A's older nonzero. **Turn** is one
  if A's older step had B's direction. Otherwise A already went against B.
  Form opportunities before checking the future. Missing future means
  unscored, never a continuation. Retain all qualifying ordered pairs.
- Outcome is one if B's mean depth in m+1 and m+2 (60–180 s ahead)
  is strictly on the reverse side of its m−1 depth from its earlier
  direction. Zero on a tie. This is net movement.

## Fixed forecast

Weight each scored file equally, then each B minute within it equally,
then each qualifying A equally. Baseline logistic model with intercept
and these columns, using s = sign of B's latest step and depth, range
and rate at m−1 unless specified. Rate is the fitted within-minute speed
in metres per second.

- s, B depth, s times (B depth − U), absolute older and latest B steps,
  s times B rate and s times B rate at m−2.
- s times (A depth − B depth), absolute latest A step, s times A rate,
  A and B range.

Fit on training rows, using their weighted population means and
standard deviations to scale each column, skipping constants. Minimize
weighted mean natural log loss plus .01 times sum of squared slopes,
intercept unpenalized. No model choice on evaluation dates. Predict p.
Compare with p + .1(1−p) after a turn only. Also compare with spreading
the same rule everywhere at the training turn frequency f, p + .1f(1−p).
Report weighted Brier errors, lower is better. Average losses with the
same nested weights on each evaluation sample.

Test gains of the turn rule over both alternatives, alternative error
minus turn error. Retain as a lead only with both gains positive
in each season and both pooled lower limits above zero. Any nonpositive
season gain defeats the rule. Otherwise unresolved. Require each
season to have both cue values and both outcomes and at least three
files with turns. Without support, no decision.

## Uncertainty and challenges

Group records touching the same UTC date transitively. On pooled
evaluation results draw the observed number of groups with replacement
from groups with scores, uniformly in earliest-date order. Keep all
their files. NumPy default_rng(2331), 50,000 replicates, linear 2.5
and 97.5 percentiles, fixed training. Report every date group, range
after one group deletion, outcome rates and missing follow-up by cue.

Two challenges on the same forecasts without refit. First, keep only
steps of at least 5 m in magnitude for all four earlier changes. Second,
require B's m−1 fitted rate strictly in the direction of its two steps,
so B has less sign of having turned already. Recompute weights on each
subset. No change in the vote. Check the labels by direct inequalities
and score differences by their linear and quadratic terms. No claim
of absent response. A future test needs direct movement and identified
arrivals. Run with NumPy and `python3 -I experiments/depth-turn-order/turn.py`.
