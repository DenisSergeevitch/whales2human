# Does the result survive a different calibration on every date?

T-3500 · 26 December 2026 · exploratory extension after the chronological test

## What prompted this

The [primary rule](plan.md) finished with log product 18.220 for
joined and −19.246 for plain. But the plain stream also exceeded
20 early, reaching 118.40. Two joined dates contributed about
16.10 of 18.22. The last three dates together lost 1.33.
We know the main scores, odds sensitivities and date deletions.
We have not profiled the nuisance parameters below. A globally
miscalibrated time-to-mark rule could also leave a large product.

## Locked test

Keep the same 767 evaluation events in order, Y=1 for C and
p=B/(A+B) with .01 per second on both sides. Use **both** arms in
one chronological comparison. The proposed conditional alternative
has q=p when plain and q=p/(2−p) after joining. Its log likelihood
gain over p on all events is the original joined log product.
This is a working scoring rule, without a claim of actual odds.

For the main rival let each date have its own arbitrary multiplier
of the C odds, **shared by both arms**. For each date maximize the
Bernoulli log likelihood over one additive logit shift δ, allowing
limits ±infinity. Compare the proposed q to this retrospective best
fit. Sum the log ratios. Predict the **terminal** ratio still exceeds
20. Failure if at most 20. Give per-date contributions. Show why
the score with a fitted denominator is bounded above by the
corresponding product at the true parameters under this new null.
This tests an equality model with nuisance parameters. It does not
test the original one-sided envelope against all recalibrations.

Stronger and weaker rivals, kept regardless of sign.

1. A single shift across all events. A separate shift for every
   (tag, REC). A separate shift by date and which side supplied the
   last mark before the forecast opened (all starts through s+1,
   last line on ties). The last rival can track a consequence
   of joining and may leave no useful within-cell comparison.
2. Allow any nondecreasing function of the original p over all
   events, then one such function per date. Group equal binary64
   scores before isotonic fitting. Report sensitivity to rounding
   the predictor to 8 decimal places with ties to even.
   This is a retrospective ceiling with no complexity penalty.
3. As a check on low power, also let the *alternative* know the
   per-date intercepts in hindsight. With the same fixed factor
   of one half after joining, compare the two maximized likelihoods.
   This last ratio is descriptive only. Do not give it the
   chronological guarantee.
4. Repeat the main date-shift comparison excluding both 061b and
   085a. Report first with clocks untouched, then excluding those
   two from all later training. This challenge is chosen after
   seeing the influence of both dates.

Use stable log probabilities. Verify the shift optimization by
two independent routes and isotonic maxima against exhaustive
partitions on at least 100 small grouped examples. Report any
numerical disagreement above 1e−6. Reuse all source pins, chronology
and restrictions of the primary plan. No fresh statistical inference.
