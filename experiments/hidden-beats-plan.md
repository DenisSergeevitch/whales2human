# If a click were missing, would the same deletion work twice?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

On Sharma et al. S01 DominicaCodas and Hersh et al. S02 v2 use the
[T-952](https://github.com/DenisSergeevitch/whales2human/pull/952)
seven-mark rule. We have seen both collections and earlier assignment
scores. No actual marks are disputed. Test whether the geometry of
a *hypothetical* missing mark recurs from one half to the next in
a single annotated call. The rival is ordinary continuity of rate
and shape. No inference about a second animal or a real omission.

At click four, given seven marked clicks, use the following features
of gaps a,b,c to predict the same features of gaps d,e,f. Keep valid
dates with two or more calls, all six gaps positive. Removing internal
mark 2 leaves a+b,c. Removing 3 leaves a,b+c. Let L=log((a+b)/c),
R=log((b+c)/a), l=|L|, r=|R| and D=log(a/c). Use exact decimals
for comparisons and strict ties unless specified. Predict greater
values from greater values, separately for these 17 questions.

1. Best residual imbalance min(l,r), primary.
2. Worst residual imbalance max(l,r).
3. Advantage of deleting mark 2, r-l.
4. Sensitivity to the choice, |r-l|.
5. Signed balance L.
6. Signed balance R.
7. Gain over ignoring the middle gap, |D|-min(l,r).
8. Loss over ignoring it, max(l,r)-|D|.
9. Average squared imbalance (L²+R²)/2.
10. Gain against the worse original neighbor imbalance,
    max(|log(a/b)|,|log(b/c)|)-min(l,r).
11. Gain against the better original neighbor imbalance,
    min(|log(a/b)|,|log(b/c)|)-min(l,r).
12. First surviving gap longer than second under the best deletion
    (ties in choice go to removal of mark 2).
13. Either deletion crosses balance (L<0 or R<0).
14. Worst deletion beats the better original neighbor imbalance.
15. Best deletion improves on ignoring the middle gap.
16. Best beats both original neighbor imbalances.
17. Worst beats the worse original neighbor imbalance.

The last six are binary. Control log gaps, log total duration,
three proportions, their sorted values and three pairwise order
signs as in T-952. Compare adding one cue with history, the training
constant, repetition and moving the cue halfway down each date's
file order, wrapping around. Train on one archive and test on the
other, excluding any test dates in training. Require both directions.
Report retained counts, losses by date, omissions and largest misses.

## Decision rule

Exploratory family within a 50-question search. No multiplicity
correction or fresh confirmation. Use ridge penalty 10 on predictors
scaled by training population SD (scale one below 1e-12), free
intercept, squared-error fitting. Score binary outcomes by Brier
after clipping to [0,1], others by absolute error. Weight test dates
equally. Report mean standardized slope over fits. For earlier data
on tags leave entire dates out. Require at least 30 cases on five
dates with variation on five dates and eight nonmodal observations
each for cue and target, except individual May tests as specified.

Fail a supported prediction if mean slope is nonpositive or error
is at least that of any control. A directional gain needs at least
1% against all, positive gains after dropping any scored date,
positive lower paired 95% bounds against all by 9,999 fixed-loss
date resamples with seed 4401, and improvement over history without
reuse where tested. Otherwise inconclusive. Never promote an
unsupported result. Verify features and predictions separately.
