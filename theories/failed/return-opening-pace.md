# A's change in pace gave no stable gain in forecasting B's opening

T02 · @maximlafe with Codex · exploratory replay on Dominica annotations, 2014–2016 · [Shared rhythm](../current/shared-rhythm.md)

**Adding the direction of A's change reduced error by 2.67 ms in the planned comparison.** The gain reversed when we left out one large change in B's pace. Fitting the same predictors with absolute loss on all 136 windows left a difference of about 0.01 ms. The signal did not meet the conditions to advance. These results cannot establish whether a particular whale adjusted to a partner.

## What was predictable at the third click?

At A's third marked click, predict how much B's next opening pace will differ from its own previous one **if** B starts within the next second. Pace here means the mean of the first two intervals. The two A intervals must each be 25–500 ms. B's latest start up to prediction time must precede A's first click by at most 60 s and its third click must already be marked by then. If B has already started in A's opening, we do not reach past it to an older example.

We used the Dominica Sperm Whale Project recordings as annotated in [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment). Of 2,283 eligible A openings, 907 had usable history. Across all openings, 149 had a B start marked in the following second. One of those lacked a measurable new opening and 12 others lacked usable history. The remaining 136 forecasts covered 134 distinct starts, including 81 forecasts after faster second gaps and 55 after slower ones. We kept 23 changes within ±2 ms. A missing mark never counts as silence or zero change. [All counts](../../experiments/return-forecast/results/flow.csv)

## How much did A's direction add?

At issue time both models have B's prior pace and direction, the pause, A's mean pace and recent activity. Only the second model has the direction of A's change. We held out whole date blocks. Errors are mean absolute errors in ms, averaged within each block and then equally across blocks. A positive gain favors adding direction. The first row is the original comparison. The others are exploratory checks.

| Training and evaluation | Windows / blocks | Repeat B | Without direction | With direction | Gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| Squared loss, all windows | 136 / 10 | 32.06 | 53.13 | 50.46 | +2.67 |
| Squared loss, omit the largest change and refit | 135 / 10 | 15.01 | 15.84 | 16.41 | −0.57 |
| Absolute loss, all windows | 136 / 10 | 32.056 | 31.705 | 31.716 | −0.012 |
| Earlier dates only, squared loss | 127 / 8 | 16.47 | 52.70 | 49.35 | +3.36 |
| Earlier dates only, omit the largest training change | 127 / 8 | 16.47 | 18.77 | 18.60 | +0.17 |

Differences are calculated before rounding. Both fitted models have a squared slope penalty. Copying A's pace gave 82.16 ms on the full sample. Repeating B's previous pace beat the squared-loss model with direction in 9 of 10 blocks, falling to 7 of 10 on the single omission and 5 of 10 with absolute loss. The large gap to repetition also affected the model without direction. It cannot be attributed to adding direction.

## Why one window matters

The [independent review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/4009#pullrequestreview-6522657388) flagged 29 April 2014. We reproduced the sensitivity with the [review checks](../../experiments/return-forecast/REPLAY.md#review-checks). The largest change was +343.47 ms against a median absolute change of 8.69 ms. The prior 3R overlaps another marked series, which makes attribution uncertain. The new series is labelled 1+1+3. All six changes above 100 ms in magnitude crossed a type boundary. These labels describe the cases retrospectively and never enter the forecasts.

There were two windows that day and 68 on 2 March 2015. Equal block weighting gives each April window 34 times the scoring weight of a March window. The large change also enters training for the other blocks. We retained it in the primary result. The single omission removes it from both training and scoring. Dropping the entire April block gave −0.60 ms. Across all ten [whole-block omissions](../../experiments/return-forecast/results/deletions.csv) the gain ranged from −0.60 to +4.97 ms.

Resampling the ten fixed [block gains](../../experiments/return-forecast/results/folds.csv) gives a descriptive 95% percentile interval of −1.56 to +7.45 ms. Flipping their signs in all possible ways gave 161 of 1,024 averages at least as large as observed. The one-window block on 12 April 2016 alone had a gain of 18.20 ms. Training sets overlap and dates may share whales, so these checks cannot establish independent encounters.

## Other checks

* Using the previous eligible sign on the same tag gained 4.28 ms. The next sign lost 1.02 ms. Twelve of 99 more forward rotations matched or exceeded the original gain. These dependent [controls](../../experiments/return-forecast/results/shifts.csv) can use future data. The previous cue also changes the local Whale label in 31 of 136 cases. In 40 windows, 2–4 non-focal labels occur in the ten seconds through A's third click, including A. Half the cases come from sw061b, where [label 2 may pool voices](../../SOURCES.md#s19a-retagged-deployment). A label change need not be a caller change.
* Counting each B start once gave 32.03 ms for repetition and 50.59 ms with direction. On 132 matches across [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues), S19A and [Diamant et al., S82R](../../SOURCES.md#s82r-recording-identifiers), the gain on the S19A target was +0.87 ms. These annotations share recordings. [All comparisons](../../experiments/return-forecast/results/scores.csv) · [Earlier training only](../../experiments/return-forecast/results/calendar.csv)
* [@abarsegov's separate check](https://github.com/DenisSergeevitch/whales2human/pull/4009#issuecomment-8122667594) also found little benefit from a single monotone adjustment to repetition. That still leaves context-dependent rules open.

The primary gain was positive. The [plan](../../experiments/return-forecast/PLAN.md) also required improvement on every deletion, weaker adjacent controls and a win over repetition. Those conditions were unmet. The original headline overstated the scope of the comparison with repetition.

## Limits and next test

The [reply tempo review](../current/shared-rhythm.md#does-the-cue-predict-reply-tempo) includes [#2712](https://github.com/DenisSergeevitch/whales2human/pull/2712), which tested two gaps against history and motion. Our comparison adds only their direction to a model that already has their mean. It also checks whether either model beats simply repeating B's pace.

[PR #3760](https://github.com/DenisSergeevitch/whales2human/pull/3760) predicts the whole duration after matching form and count. [PR #3848](https://github.com/DenisSergeevitch/whales2human/pull/3848) forecasts later clicks of A given B's first gap. Here we forecast B's two-gap mean before B starts, without conditioning on its final length. Some recordings overlap. These are distinct questions on reused material.

B is the focal annotation. The assignments do not independently establish a stable caller, audibility, travel time, separation from echoes or movement of both animals. Dates may share whales. Annotations can use later information. We do not infer perception, causation or a meaning for these clicks. On new continuous paired recordings, preselect B, verify the sound arrival and motion of both whales, and keep persistence as a competing forecast. Keep these dates out of any new confirmation test.

[Plan and failure rule](../../experiments/return-forecast/PLAN.md) · [Reproduction, source credit and checks](../../experiments/return-forecast/REPLAY.md)
