# T-1268 · A short pause after accounting for both roles' pace

Exploratory plan · @SeiOkami with OpenAI Codex · 2026-12-22

On [S19A, #1268](../theories/current/shared-pause.md) reported that a
marked start was more likely to change its local role after a gap
under 2.5 s. The cut was chosen after scoring. Keeping order and
within-role rhythm forces some short switches
([#1340](../theories/current/pause-floor.md)). [#1294](../theories/current/role-clocks.md)
and [#1262](../theories/current/role-recovery.md) already used elapsed
time since each role's last coda. [#1316](../theories/current/pause-across-tags.md)
compared the cut across tag views. Open #1447 shifts whole role series
on S19A. Here the test is whether the fixed cut improves prediction
after estimating each role's recent pace from its own completed
intervals on the S01 annotations. These earlier results were known
when this plan was written. No S01 score for this comparison was read.

## Decision and sample

At the observed start of X, predict whether X has a different local
label from the immediately preceding coda A. A is the putative sender
and B is the other role already present in the recent history. This is
a classification at onset, with zero advance warning, for a next start
within 10 s of A's start. A third label counts as a switch and is
counted separately. A short recorder gap from A's final marked click
to X's onset is expected to increase the fitted probability of a
switch. Anonymous role labels and marked clicks support only an
annotation-level result. Local sources, movement, echoes, propagation
and the arrival time at B cannot be independently verified here.
There is no observation of silence or of an identified recipient.

Use the [S01 dialogue CSV](../SOURCES.md#s01-dominica-dialogues) at
`7228c8eed2cc27ddd23b74c51aeccec9d762389e`, SHA-256
`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
Use REC, TsTo, Whale, nClicks and positive ICIs to reconstruct marked
end times. Keep the seven development dates (2014-04-16, 2014-04-24,
2014-04-29, 2015-03-02, 2015-03-19, 2015-03-26, 2015-03-31).
Exclude the six further dates, already scored by F04. Known repeated
views and possible S06/S19A reannotations stay in the same date group.
The primary sample keeps one view per candidate duplicate exchange,
using the onset-offset rule from
[#1055](../theories/failed/reply-shortening.md). This is a retrospective
view-selection rule applied equally to all models. Take the published
one-tag-per-date check as a stricter sensitivity. Every date is reused,
including dates used in W01, W02 and T02 work. No fresh encounter is
reserved. Annotators' source assignments are retrospective. Use only
the pinned table and publish code and aggregates with source credit.

A recording excerpt is one REC. Within it, break segments on start
gaps above 10 s, unusable marks, starts within 10 ms of each other,
or a coda that starts before the previous coda ends. At each retained
start there must be exactly two distinct roles in the preceding
unbroken segment, both with at least one earlier positive end-to-start
interval between consecutive codas of that role in the segment.
Require A to have ended at least 10 ms before X. The role set and
interval estimates use only rows preceding X. The outcome needs
a usable annotated label at X. Call shape or end time at X, when
applied to the input validity check, is retrospective and never a
predictor. Publish the gate counts, dates, and uncertainty around
recorder and biological coverage. Calculate personal pace as the
median of up to three most recent own intervals for each role.

## Models and verdict

Both models use A's log count and log duration, the last two and last
three roles' repeat flags, the log of one plus the latest and median
of up to three completed between-coda gaps in the segment, and
`log1p` plus `exp(-elapsed)` transforms of each role's time since its
last end at X. All times are in seconds. Include each role's
`log1p(elapsed / median own gap)` and `log1p(median own gap)`
to let recent individual pace explain the order. Past shared tempo
and prior order can explain differences without a timed reply.
The expanded model adds only the indicator that the X gap is
strictly below 2.5 s. Neither model reads X's label or clicks as a
feature. The past comparison substitutes the indicator for the most
recent completed between-coda gap, with the same matched sample and
date folds. It is a temporal comparison, not a randomized null.

Leave one date out. In training, standardize predictors with each
date given equal total weight. Fit a linear probability model with
weighted mean squared error plus 0.05 times the squared slopes,
leaving the intercept unpenalized. Clip predictions to [0, 1].
Score each date's mean Brier loss and average dates equally. A
substantive gain requires at least four dates, 100 starts and at
least 20 of each outcome overall, an improvement of at least .005,
a positive indicator slope in a strict majority of folds, strictly
more than half the dates improving, a positive gain in a complete
refit excluding the largest scoring date, and a better score than
the past-gap comparison. Below the coverage floor the test is
inconclusive. With coverage, missing any criterion fails the
stated prediction. A date bootstrap of saved fold gains (10,000
draws, seed 1268) is descriptive because folds share training data.
Report the score-deletion range, full-refit largest-date result,
one-tag-per-date sensitivity, and the refit on gaps from 2.0 to 4.1 s
inclusive to show whether the result is driven by gaps below the
published region of shared support. At equal predicted probabilities,
the switch classifier flags probabilities of .5 or higher.

Reconstruct candidates with a second implementation and independently
recount coverage, outcomes and the cutoff contingency tables by date.
Export source-row locators and every classification miss to a local
file on request. Verify on a synthetic sequence that changing target
labels or subsequent rows does not change the features at a fixed
start with the same preceding record and fixed view selection.

Run after implementation with a standard-library Python 3 interpreter.

```sh
python3 -IB experiments/personal_pause.py "$D/S01/sperm-whale-dialogues.csv"
python3 -IB experiments/personal_pause_check.py "$D/S01/sperm-whale-dialogues.csv"
```
