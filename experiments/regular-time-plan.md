# Does an unexpected change in regular clicking carry to the next whale?

@vezmenov · 2026-12-20 · exploratory · [shared rhythm](../theories/current/shared-rhythm.md)

[S148M](https://doi.org/10.17630/73a5ddb2-78b0-4e99-a56b-6fc6c48e8a7b)
Norwegian 3S deployments. [#148](https://github.com/DenisSergeevitch/whales2human/pull/148)
used a feeding buzz to forecast strokes, [#95](../theories/failed/shared-foraging.md)
predicted buzz starts, [#153](https://github.com/DenisSergeevitch/whales2human/pull/153)
targeted a pause after a buzz. Here ask about the **amount of regular
clicking** in B's next minute, conditional on recent clicking. Unlike
[#214](https://github.com/DenisSergeevitch/whales2human/pull/214) these
are minute summaries on two tags, not coda onset intervals.

I previously studied the recording clocks, depths and buzzes on these
dates. I checked the schema, baseline availability, RC_prop range 0–60
and complement with buzzes, without joining regular activity outcomes
or scoring this question. The readme calls it a proportion. Keep the
released 0–60 units, interpreting them as time in a 60 s bin. Require
that dividing by 60 gives valid proportions. Do not equate missing
marks or zero regular time with silence.

## Competing explanations

I predict a positive carryover. Add 10% of A's unexpected regular
activity to the context forecast for B. A feeding buzz consumes part
of the same minute, common diving conditions might suppress both
trains, and both animals may already be turning. Include A's completed
movement and buzzes in the context forecast **and** use them to
predict A's regular time. If simple synchronized depth or feeding
explains the association, little should remain. Tags identify
different wearers within these deployments. The table cannot verify
audibility, solve source errors, establish distance or identify a
cause. Do not transfer a cue before its marked minute is over.

## Cases and fit

- Use the published Start_UTC bins within each deployment group,
  no shifts of one tag alone based on attachment time. Respect the
  [#101](https://github.com/DenisSergeevitch/whales2human/pull/101)
  and [#157](https://github.com/DenisSergeevitch/whales2human/pull/157)
  recording clock checks. Use Baseline only. Require consecutive
  60 s rows, finite depth, pitch, strokes, buzz and regular activity
  fields for histories and the cue, finite initial depth and RC_prop
  for B's outcome. Keep each overnight deployment intact.
- Issue at B's first depth measurement. Require B ≥100 m, some
  regular clicking in the preceding minute and five complete minutes
  of history. Use the latest A minute ending at least 30 s earlier,
  with five preceding complete minutes. Require A ≥100 m at start
  of that minute and some regular activity in the preceding one.
  Predict a change even if A ceased altogether. Abstain on gaps.
- Fit on the 2005 sw05_199a/b/c trio, all six ordered pairs. Pair
  rows sharing a recipient minute are correlated. Freeze training
  before comparing the two directions of each sw17_182a/b and
  sw17_186a/b transfer pair. Use no other tags. Test the ordinary
  last B value, B history only, full context, and full context plus
  the A residual. Bound all predictions to [0,60].
- For each history use initial depth, depth change over one, three
  and five minutes, absolute one-minute change, depth above 300
  and 600 m, last pitch and strokes, last regular and buzz times,
  latest buzz count, and three- and five-minute mean regular activity.
  Context adds A history, A's cue mean depth, pitch, strokes, buzz
  count and time, and absolute difference between A's mean depth
  and B’s initial depth. Predict A from its own history and completed
  movement and buzzes. Fit each ridge regression with training mean
  and population SD, unpenalized intercept and penalty 20 on summed
  squared loss. Do not learn the residual weight.

## Falsification and checks

Use mean squared error averaged equally over directions per
deployment group. Require ≥1% improvement over each B baseline on
both transfer groups, positive gains over context for each recipient,
and at least 40 cases per direction and ten distinct B minutes
below 30 units per group. Otherwise reject a loss or label sparse
support inconclusive. Require improvement also against subtracting
the same residual and a constant change of the same mean size and
sign per direction. The latter uses all test cues as a diagnostic.
Randomly rotate each direction’s A residuals by nonzero offsets
999 times with seed 148. Require upper tail ≤.05 for each transfer
group. Rotation keeps B’s actual history and local cue distribution
but can disturb slow dive context and shared causes.

Check deletion of each contiguous ten-minute block on the shared
clock, and B baselines adjusted by the mean of their previous five
available prediction errors in the same direction (zero until
five complete forecasts). Require positive savings in these checks
too. Show losses when restricting to cues and outcomes preceded by
at least 30 units of regular activity, to A minutes without a buzz
and to A minutes with one. Do not tune on test outcomes. Rebuild
the pairing and scores independently. Report all losses, abstentions
and example rows. Replay with a pinned external minute archive
and `python experiments/regular_time.py FILE`.

## Before the first score

The input assertion based on nanmin reported an all-NaN slice for
199a. Its R missing values have a different NaN representation.
Direct finite counts show 1,055 of 1,539 complete duration pairs.
Validate bounds on complete pairs explicitly. Selection and fitting
are unchanged. No scores were produced before this correction.

## After the two transfer scores

On 141 and 181 opportunities the adjustment reduced context MSE
119.979 → 119.432 and 166.754 → 165.983. B history alone did
better on both (117.274 and 165.387). Only three low minutes in
the first sample, one losing direction in each, and a negative
calibrated saving and block reversal in the second. The planned
test fails to support a candidate. Keep it unchanged.

Diagnostic only. Does the cue add anything to the stronger B-only
forecast? Apply exactly the same update and reverse, constant,
rotation, ten-minute deletion and calibration checks on that base.
For each direction show the gain on the same no-buzz and active
subsets. Also compute a hindsight ceiling on the *unclipped* fractional
MSE saving from any common positive coefficient in place of .1.
Fit one slope per date to the errors of the bounded B-only forecast
using A’s residual, with equal weight by direction. This is not a
new prediction, excludes clipping the final sum and cannot confirm
anything in these samples. No new tuning or claims of replication.
