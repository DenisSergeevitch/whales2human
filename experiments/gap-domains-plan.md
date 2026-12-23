# Do gaps entering or leaving a wearer's usual range predict its next call?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

Reuse exactly the consecutive P-A-B turns and exclusions of
[T-954](https://github.com/DenisSergeevitch/whales2human/pull/954),
including S19A focal credit vetoes, one tag per day and S04 sheet
and duplicate vetoes. Known timing results on all these recordings.
This tests the whole distribution of gap lengths, ignoring their
order, rather than time shares by position.

At the annotated end of local other A, predict the profile of the
next same-wearer B relative to earlier wearer P. Require P finished
before A, B at least 50 ms after A, successive starts within 30 s,
three marks per call and no gap below 10 ms in either opening pair.
Condition on a marked B and on quality. A may represent several
callers. No claim about silence, identity or acoustic arrival.

Compute these 17 features of X against P, once for X=A as cue and
once for X=B as outcome. Expect a positive slope each time. With
log gaps, form every difference X minus P at equal pair weights.

1. Mean sign, ties zero (primary).
2. Median difference.
3. Root mean squared difference.
4. Mean positive part, including zeros.
5. Mean magnitude of the negative part, including zeros.
6. Median absolute difference.
7. Standard deviation of absolute differences, population convention.
8. Mean distance from X gaps to nearest P gap.
9. Mean distance from P gaps to nearest X gap.
10. Largest distance from an X gap to nearest P.
11. Largest distance from a P gap to nearest X.
12. Fraction of X above all P.
13. Fraction of X below all P.
14. Fraction of P strictly inside the X range.
15. Intersection length of log ranges divided by total span,
    one if total span zero.
16. Mean absolute displacement between corresponding log quantiles,
    integrated on (0,1) using empirical inverse CDFs.
17. Root mean square of these quantile displacements.

Rival: two comparisons to P can look similar by construction.
History includes the same statistic of P against itself and of A
against itself, log count of intervals, log total, log first and
last gap, mean and SD of log gaps for each of P and A, log start and
end separations from P to A (A start as right edge). Compare the
added cue with history, training median, P against itself, and every
other same-date A against the true P as a replacement cue at fixed
history. Repeat without reuse of any row, keeping earliest turns.

Fit only on earlier dates. Hold each out in turn, then test separately
on both May dates using all earlier dates. Require 10 rows per May
date and varying cues. Lose on either supported May date against any
control and the broad transfer fails. Require both to win for advancement.
Report all eligibility counts, date losses and counterexamples.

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
