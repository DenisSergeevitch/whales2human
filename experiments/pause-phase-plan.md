# Does the pause still stand out when whole sequences move together?

T-1268 · @d0kukin with OpenAI Codex · 22 December 2026 · exploratory

[The original test](shared-pause-plan.md) shuffled pauses separately.
I know its [gain of 0.006827](../theories/current/shared-pause.md) and
worked on [#1340](../theories/current/pause-floor.md), including the
individual gaps. That bound concerns a 2.5 s rule on all arrivals.
Here test the original **fitted model inside the shared range**. I have
not scored it on shifted sequences.

## Prediction

At a marked start, does the pause since the last call ended help tell
whether the local label changes? I predict the measured gain will beat
at least 95% of gains when labels keep their own rhythms but their
relative timing is drawn afresh. The rival is that order, each label's
timing and the length of the exchange already give comparable gains.
There is no verified listener, opportunity without an arrival or
forecast of a future start. The comparison itself knows the answers.

## One reused sample

Use the pinned [S19A](../SOURCES.md#s19a-retagged-deployment) CSV at
`aab40e2`, [date key](galapagos-ocean/extensions/dominica/deployments.csv)
and [#1340 rules](pause-floor-plan.md). Check both hashes and match
all 1,049 starts, 415 changes and 291 runs to the parent analyses.
Keep the fourth and later calls of each run after the same label,
focal, release, tie, overlap and 10 s checks. Keep durations and all
markers within a run. Missing marks need not mean silence.

Hold out each date in turn and train on the others. Include 16, 24
and 29 April 2014, 2, 19, 26 and 31 March and 1, 7 and 10 April 2015,
12 and 24 April and 12 and 13 May 2016. All are spent. Group all
tags on a date. S01, S06 and other views can share events, and some
wearers recur. No new test set or claim across individuals.

## Change one comparison

In each run fix the first and last starts. Give every label one shift,
the same for all its calls. End labels therefore stay put. Draw uniformly
over the allowed shifts of the rest, independently by run. Require
nonnegative pauses and at most 10 s between consecutive starts. Use
bounded uniform proposals and reject illegal joint draws. Fixed runs
stay in. Show how many scored changes can move and how many can cross
2.5 s. This reference keeps the entire time span and both neighbours
of the run in place. It assumes uniform placement inside those limits.

Draw 999 tables with Python `Random(20261222 + i)`, i = 0 to 998.
Use one table for all folds of a draw. Update **both** the current and
previous pauses. Recompute each fold's 10th–90th percentile overlap from
training dates, then refit both [parent models](shared_pause.py). Retain
their date weights, ridge, predictors and scoring rule. Score dates
with at least ten eligible starts and at least three of each outcome.
G is the equal-date drop in mean squared probability error when adding
the current pause. Verify the observed result before interpreting draws.

## Decision and checks

Count draws at or above observed G, adding one to numerator and
denominator. Count draws with fewer than six scored dates against the
prediction. If those exceed 5% or the observed score has fewer than six
dates, call it inconclusive. Otherwise an upper tail above 0.05 defeats
the prediction. A pass only distinguishes this placement reference.
Shared calls on different recorders make this a simulation comparison,
not a population significance test.

Report date scores, eligibility, the reference distribution and influence
of dropping each date from the mean without refitting. Repeat with one
tag per day as in #1268, and separately allow the last start to move as
in #1340 (fixed membership, run lengths can change). These checks and
the all-arrival short-switch counts do not decide the result. Report any
reversal. Recheck independently and show individual errors. Replay with
`python3 -IB experiments/pause_phase.py "$D" --details` using the
[parent inputs](README.md#who-calls-next-after-a-pause-t-1268).

## Additional diagnostics during the run

I have seen the observed scores and the first simulated gain (0.004152
with the span fixed). Before reading the aggregate, record two descriptive
counts for the same 999 fixed-span draws. Changing the fitted range can
change which dates qualify. How many draws retain exactly the 11 observed
scored dates, and how many of those reach observed G? Separately, among
draws with at least six dates, count those reaching observed G **and**
improving at least two thirds of dates with a positive mean after dropping
any one date. These counts leave the decision unchanged. They do not
repeat the parent's separate permutation test inside each draw.
