# Will uneven search clicks on one tag precede uneven clicks on another?

@Oyshoboy · exploratory T02 extension. Reviewed T-52, #526 (coda replies),
#241 (empty windows), #216 (regular time), #429 (next click), #480 and
#527 (turns), including prior analyses and input specifications, no
scores for this target. All five Dominica dates are spent. A and B are
different tag streams, provisional wearers. Shared changes in prey pursuit
or detection could alter both rhythms without either animal following.

Use #527 (3c261974) inputs, clocks and release caps. On first tag time
every 10 s in overlap, both directions, require both depths ≥50 m,
absolute pitch ≤45° at t. Use only marks within each (start,end] bin.
Require ≥7 marks and all gaps 0.28–1.5 s with both edges within 1.5 s.
Reject whole bins including rapid repeats or breaks, never stitch.
Veto if a five-mark train matches across tags (starts within 3 s,
four gaps within 3 ms each) ending on the later tag in (t−40,t].
Measure J = log(1 + 100 median absolute successive gap change / median gap).
This discounts one bad gap. Require consecutive ten-second bins ending
t−15,t−5 on A and t−10,t on B. Forecast at t after a nominal five-second
travel allowance. High cue if A's J rose ≥0.4 (about 50% on shifted scale).
Predict higher J in B's next ten seconds conditional on qualifying.
Count unavailable and broken follow-up separately, no silence inference.

Leave each first-four date out, keep both directions together. Separately
score April 1 once from those four. Ridge with training z scores, sum
squared loss plus 10 times squared slopes, free intercept. B history
includes both J, median gaps, counts, last gaps, current depth, ten-second
depth change and pitch. Shared adds corresponding A features except latest
J, absolute depth difference and median pace difference. Raise shared
prediction by 0.10 times (high indicator minus shared ridge prediction
of high clipped to [0,1]). Compare date-mean MSE (sum squared misses /
scorable forecasts per date), list every error. Require ≥50 scores and
≥10 each cue class per date else inconclusive. Retire if development
gain below 1% against either baseline or fewer than three shared wins.
Otherwise require positive gain over shared after each date omission,
lower 2.5 percentile of all four-date bootstrap means above zero,
April gain positive, and beat ≥95% of 999 random nonzero rotations of
the high indicator within date and direction (fixed trained forecasts).
Other gate misses inconclusive.

Challenge with second clock ±1 s and April ±11.27 s, tighter gap range
0.35–1.2 s, broader shared veto 10 ms, B not already rising and a
future A placebo (bins ending t+20,t+30, compare on common rows).
Require positive development gain in each applicable stress test and
larger than placebo for a candidate. No confirmation without independent
tracks and verified arrivals. Run python3 -I experiments/search-jitter/score.py DATA
and independently reconstruct counts and scores. No tuning.
