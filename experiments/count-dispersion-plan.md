# Does a peak above the usual rate signal a less predictable click count?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

This is a challenge to a selected result. Before scoring, a local
50-question screen recorded the direction, target, project split and
history comparison. Twelve questions included here in the selection
accounting concerned motion and foraging. This was the only one of
those twelve to pass all screening checks. There was no public
preregistration and no correction for selecting a question.

On consecutive numbered buzzes in one dive of one tag, issue the
forecast at the annotated end of buzz k. Expect a higher peak relative
to the median in k to predict a larger absolute change in log click
count from k to k+1. A longer chase or processing differences could
drive both. Condition on the next buzz existing. No partner inference.
Use Zaffina et al. data, commit 8ae26d84773c1748a65d23e0a3a6799161f6f79e.
Unlike [#622](https://github.com/DenisSergeevitch/whales2human/pull/622),
predict instability in number, not duration or direction. Reuse #682 data.

Original screen: require all three events to have acoustic and movement
fields including 3D speed and pre-buzz vertical speed. DSWP 2,986 and
CETI 2024 194 triples. Training-standardized ridge with free intercept
and penalty one. History is order, previous and current log duration,
median rate and count, and preceding absolute log count change. Add
only current log peak/median. Clip below at zero. Equal test unit MAE
.334564 vs .333719, compared with .334214 after rotating the cue by
half a dive. Smallest gain dropping a test unit +.000444. This is a
weak lead despite the positive sign.

## Challenges frozen now, before scoring these extensions

1. Remove the unrelated movement requirement, including future movement.
   Retain only finite acoustic predictors and next count. Train again
   on all eligible DSWP triples. Test on all eligible CETI units and
   separately the units without motion in #704.
2. Compare to repeating the last change and to the training median
   absolute change, a constant optimized for absolute error. Also
   refit on greedily disjoint triples in both archives.
3. Compare the real and shifted cues within the wider sample. Show
   all test-unit errors and a conditional 95% paired bootstrap interval
   with 10,000 unit draws. Reconstruct triples and predictions separately.

Reject the portable improvement if the widened-sample slope or gain is
nonpositive or a simpler constant beats the augmented model. Otherwise
leave open unless the cue beats all rivals, has positive lower interval
bound and improves in both sensitivity samples. These data cannot
independently confirm a selected association.
