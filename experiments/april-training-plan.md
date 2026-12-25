# Is it the April labels or just the April training examples?

@TeaOwl with Codex. Exploratory on spent Dominica dates. I read
[T-244](../theories/failed/vowel-move.md) and the [T-467 report](https://github.com/Waland2/whales2human/blob/6e7ee3ce37511b7f9356344a403298778b514d07/theories/failed/pitch-labels.md).
I know the earliest disjoint automatic gain (+5.44 square degrees),
April test gain (+20.60), loss after removing April and refitting
(-9.53) and sampled-set results. No new scores seen. This separates
the two changes and tests whether correctly pairing the seven April
categories to their movements matters for predicting later dates.

Use T-244 default past-only sensor indexing and controls, on the T-467
intersection of hand and automated a/i calls, greedily retain earliest
per recipient at least 50 sensor samples apart (116 targets, seven
on 29 April 2014). Verify parent scores before interpreting results.
At A's final click, predict B's absolute pitch change over five seconds.
Use the T-244 date-held-out ridge and compare the same history, depth,
activity and rhythm features with and without the automatic category.
No missing category substitutions. Tag assignments and whole-record
clock calibration inherited. The prediction is retrospective.

Primary score: equal-date mean reduction of MSE on the three 2015 dates
only, each held out in turn. Compare training with April against
training without it on identical tests. Separately show the April
test fold. If April improves transfer through the particular calls,
the score with April should be positive, beat omission, and strictly
beat the mean over every distinct reassignment of the seven April
labels preserving their counts by at least 1 square degree (one fifth
of the known approximate full gain). Require positive gains on two
later dates and after dropping any one later test date from averaging
without refitting. Otherwise fail. No alternative assignments means
inconclusive for specificity. Report exact rank including ties
(tolerance 1e-8), circular shifts preserving runs, individual misses
and the result of deleting each April training case. Repeat with
hand labels. April could simply stabilize movement coefficients
under a depth shift. Compare how the baseline and augmented errors
separately respond to adding April. No independent replication.

Run python -I experiments/april_training.py DATA --rows with T-244
inputs (S01, S06, S19A, S58B) and check selection and arithmetic
independently. Keep the parent failure visible.
