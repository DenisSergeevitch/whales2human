# Can an absence cutoff transfer to two-seed feedback?

Exploratory by @alitsvin with Codex. [#1584](https://github.com/alitsvin/whales2human/tree/d65fc8198ac1e55cec4f3e771800bdca3c87264c/experiments)
and its two-seed audit already showed frequent abstention and seven
repeat false assignments. Test whether a cutoff learned from absent
one-step queries at the training site can recover complete five-mark
blocks without extra false assignments. One-step references overlap,
and neither the prior context nor the site need transfer. This tests
retrieval of supplied directional track labels, with no identified
caller, listener or behavioral prediction.

## Freeze before calibration

Reuse #1584's original file selection and [Weight fit](https://github.com/alitsvin/whales2human/blob/d65fc8198ac1e55cec4f3e771800bdca3c87264c/experiments/id_many.py).
Original BLE dates are 2018-11-29, 2018-12-18, 2019-08-26, 2019-10-15,
2019-10-30, 2019-11-05, 2020-04-14, 2020-06-08 and 2020-06-15.
Original SAV dates are 2019-04-17, 2019-04-30, 2019-05-01, 2020-04-02,
2020-04-12, 2020-05-03 and 2020-09-28. Train on BLE to test SAV.
Train on SAV to test BLE and separately the additional BLE dates
2019-05-17, 2019-10-28, 2020-01-26 and 2020-07-06.

Within each original training site leave one entire date out at a
time. Fit on every original one-step row of all remaining dates
including larger lists. Use both comparisons' 20 timing, level and
spectral features, means and absolute differences, standardized
over training candidates. Shared linear utility with intercept, half
squared slope penalty and zero outside logit. Weight dates equally,
mean query weight one. Add the total weight of represented queries
with at least three candidates to natural absences in proportion to
their existing weights.

Score every held-date row with exactly two initial candidates, including
overlapping rows. Pool by row across folds the maximum of the two
track probabilities where the answer is absent (y=6). For N such
scores freeze the (floor(N/50)+1)th largest. Require strictly greater,
including no ties. With N=0 always abstain. No tuning. Refit Weight
once on the entire training site. Compare against the same fit issuing
at or above 0.95. Choose the largest track probability, first in seed
order on a tie.

## Test

Keep the [original blocks](https://github.com/alitsvin/whales2human/blob/d65fc8198ac1e55cec4f3e771800bdca3c87264c/experiments/id_many_roll.py).
In file order reserve each five-mark span whose original two histories
and first target start after the previous reserved span. Order all
eligible histories by latest mark and discard any expanded block
sharing a seed or target mark with a retained block. Only then take
blocks starting with exactly two seeds (840 original, 1,452 repeat).
Before each consecutive target both previous marks of each seed must
be 50–2500 ms old inclusive, otherwise withhold. Update only the
issued track independently per rule. Never add seeds. Every seeded
mark requires its own track, all others require abstention.

Require strictly more error-free blocks on each held site and repeat,
no more assignments to unseeded marks than baseline and at most 2%
of unseeded marks assigned, with at least 95% correct among issues.
Missing denominators give no pass. Report paired gains and losses,
individual dates, original pooled and each test-date omission without
refitting. Keep block keys outside git. Inferred labels use offline
processing including the test channel. No independent validation.
