# Does a disputed history change forecasts elsewhere?

The change in #3860 on the same 70 S19A/S06 windows (March 19, March 31
and April 1, 2015) could reflect one unusual input or a change in the
fitted model carried to other dates. Only the latter can change errors
on the other dates when restoring that one history.

Before scoring, predict that restoring the 12 versus 1 history
(restore1 versus common in #3860) changes absolute prediction error
more through refitting on the other folds than directly on March 19.
The large prior movement of a rare case could give it leverage in
training. The rival is a local change, amplified by equal date weights.
Use forecast 2729 for B's four seconds of upward travel starting one
second after B's marked end floored to tenths. Keep the same prior
motion baseline, gaps, sample, clipping and fitting procedure.

For each of BB, AB, BA and AA take absolute error under restore1
minus absolute error under common. Average absolute values over the
four views, then cases within dates. Divide each date by three.
Compare the sum for March 31 and April 1 with March 19. Require
joint support and a lead above 1e-10 m. A tie or local win defeats
the prediction. Also report signed differences with the same weights
(positive means worse), so sensitivity cannot be read as improvement.
Keep both date contributions separate. Check all unchanged cases on
March 19 are identical and reproduce the parent history contrasts.
Run all ten batches of 2,000 related components once, no reselection.
Check independently from source and stop. This is retrospective.
Neither caller nor arrival is verified. Only unused synchronized
paired audio and depth across dives could support a new response test.
