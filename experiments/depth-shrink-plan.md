# Can shrinkage reproduce the spectrum gain?

@alitsvin with Codex. Exploratory reuse of [#1065](spectrum-depth.md),
[context](depth-context/README.md) and [#1172](https://github.com/DenisSergeevitch/whales2human/pull/1172).
Prior scores and variance decomposition seen. Smaller probability swings
could account for the manual advantage without measuring depth.

Use the same pinned S19A, S58B and S06 history panels and exclusions
as context, 800 manual calls primary and 693 automated as sensitivity.
One focal annotation per eligible call. Estimate its i label given
completed rhythm, count, duration and known recent label history.
No listener, future horizon or verified sound source is inferred.
Hold out all views together by date, one scored tag per date.
2014-04-16 106a, 2014-04-24 114b, 2015-03-02 061b, 2015-03-19 078a,
2015-03-26 085a and 2015-03-31 090a. No partial dates or new sources.

For each outer date, refit the original simple logistic rule with and
without onset depth on the other five dates. Separately for each model,
choose the fraction of the probability to replace by the pooled training
i rate (0 to 1 inclusive) minimizing equal-date Brier loss in inner
leave-one-date-out fits. Use only the four inner training dates for
each inner rate, vocabulary, scales and coefficients. Recompute those
on five for outer prediction. Repeat for full context as a sensitivity.
Stop if coverage or original losses disagree.

Predict that shrunken simple predictions without depth match or beat
raw depth on mean manual Brier loss (no margin). Require this to hold
after dropping each date score without refitting. Higher mean loss
fails the prediction, a fragile win is inconclusive. Report daily scores,
weights, equally shrunken-model comparison (each tuned separately),
and date-centered residual losses to distinguish changes in daily means
from changes within dates. Check weights against a numerical optimizer.
Replay with python3 -IB experiments/depth_shrink.py ../inputs.
