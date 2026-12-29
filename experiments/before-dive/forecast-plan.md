# Follow-up plan for forecasting on excluded days

This is an exploratory follow-up to the [paired comparison](comparison.md).
Both its outcomes and [#4430](https://github.com/DenisSergeevitch/whales2human/pull/4430)
were known when choosing this test. The larger early gap +.172,
smaller late gap +.103 and failed +.08 contrast target motivated
the question. Selection after seeing those same days can favor the
new test even if every fit excludes its evaluation day. Nothing
here can reverse the first decision or establish independent
replication.

## Question

Starting from matches to the **earlier movement history**, does
a single extra offset learned on coda days reduce squared error
at codas on other days? A positive mean gap does not imply a
positive answer. The offset itself is estimated with error.

## A new roster independent of coda duration and late matching

Use the same data, exclusions and phases. At an integer minute a
with known phase, let t=a+2, without inspecting the duration or
the state at the coda end. Require depth coverage from a−30 to
t+18 and no accepted coda overlapping [a−30,a+1). The indicator
is any accepted coda onset in [a+1,t), giving one trial per such
minute. Other eligible minutes are controls. Thus the current
indicator is assigned retrospectively from onsets alone. Known
coverage is still required. This is not a real-time detector.

Use the same phase, age, depth, exposure, cycles and equal-day
weights as the paired test. Match at a **also on the sign of
the preceding three-minute net movement**. Use only control days
in the training set, with at least ten cycles on at least three
days for each forecast. Exclude the target's entire day from all
its matching and fitting. Do not select by the original 29 codas
or by whether a later match exists.

## Fitting and tests

1. Hold out each day. For every other day with eligible codas
   use the remaining training days, excluding both their day and
   the held-out day, to forecast movement 6 to 18 minutes after t.
   Learn one offset by averaging actual minus forecast at the
   training codas, first by their day then equally across days.
   Require at least eight such training days.
2. On held-out codas with support compare the control forecast
   from training days to the same forecast plus the fitted
   offset. Use squared error without clipping, giving each test
   day equal weight. Report gain as baseline loss minus adjusted
   loss. Recompute clipped to [−1,1] as a check. Also repeat with
   each day omitted entirely from training and testing, refitting
   for every held-out day.
3. Fit and score again for the mirror outcome t−18 to t−6.
   The primary prediction requires at least eight scored days,
   positive future gain overall and in every day omission, and
   a gain above that for the mirror. Missing comparisons preclude
   a positive decision. The criterion has no nominal error level.
   Report day wins, omit-one-day range and absolute loss.
   Independently verify the score using the within-day mean
   residual and the identity 2 times offset times mean residual
   minus offset squared.
4. Context checks without a vote. Repeat without the trend match
   and with the matching time moved to t and no trend. As a check
   on specificity, find controls on the same held-out tag in
   another cycle at least 54 minutes away, matching the primary
   early features. Apply the learned offset there as if a coda
   had been marked. Compare gains at codas and their control
   moments on the common subset with at least one such matched
   cycle and forecast support. Give cycles equal weight within a
   target. Fewer than eight paired days leave specificity unresolved.

A useful correction need not be specific to sound. The phase
measure may be too coarse, or annotation and motion may share
a cause. Do not identify a source, listener or cause. The next
test would freeze the rule on entirely different recordings with
separately assigned sources and timing.
