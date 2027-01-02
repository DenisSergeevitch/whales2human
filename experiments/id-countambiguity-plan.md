# Does a close runner-up height gap flag an unreliable count and timing set?

Exploratory by @alitsvin with Codex. [#2262](https://github.com/alitsvin/whales2human/blob/b3059b60fa736a8dd8c743c054b7a9c1ef67389d/experiments/id-gapcount.md)
froze the predicted count and measured errors. #2255 and #2260 tested
a fixed seven-pick quota. The separate id-gapempty study concerns
any worksheet entry. Here forecast whether all times of the already
chosen count match. Prior outcomes are known. A close second gap
could indicate competing count boundaries. Small predicted counts
may simply be easier. No source, identity, listener or behavioral claim.

## Fixed sample and target

Use all 1,510 Remote and 1,147 S04 rows of the published #2262
decisions. Whole nonoverlapping seconds from file start with 1–12
worksheet entries, including clipping, ties and close marks. The sample
uses reference counts for eligibility only. At the end of the 20 ms
filter margin use the published channel-one heights of up to 13 peaks
(3–20 kHz Butterworth order four forward/backward, greedy descending
absolute local maxima with earlier ties and >10 ms separation). At
ranks 1 through 12 compute natural log height divided by next height
(log of the ratio), zero for missing or nonpositive heights. Predict k
as the earliest maximum. Define M as that maximum and D as M minus
the next-largest gap including ties, so D is zero on a tied maximum.
Require identical k and full-time flags to #2262. Full means equal
counts and sorted strongest k picks matching sorted target times
within 192 Remote or 120 S04 samples inclusive (2 ms). No timing or
worksheet information enters the predictors.

## Transfer without tuning

Fit on every eligible second of the opposite corpus with equal weight.
Compare its constant training fraction of full sets, logistic M alone,
and logistic M+D. As a diagnostic compare k alone, M+k and M+D+k.
Represent k by 12 unscaled binary indicators. Standardize M and D
by training population means and SDs (one if constant). Minimize
summed binary log loss plus half the squared coefficient norm excluding
the intercept. No tuning or selection by predicted count.

Require positive fitted D slope and lower mean squared probability
error (Brier) for M+D than both M and prevalence on both panels and
after each test date-group omission leaving >=100 seconds. No refits
for omissions. Show each date or filename proxy group, all omissions,
equal-file averages and each predicted k. Require a lower M+D+k error
than M+k overall and at equal weight across observed k on both panels
before crediting a gain beyond predicted-count composition. Also show
the same control excluding k=1. Preserve every result. Adjacent seconds,
shared filter context and reused files preclude independence claims.
Verify predictions and scores by an independent fit.
