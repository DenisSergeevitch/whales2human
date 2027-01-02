# Why does even strict alternation sometimes pass?

Exploratory supplement, 27 December, after the main scores and initial
2,000 panels per setting. The frozen verdict stands. In that first batch
882/2,000 strict alternation panels passed the forward rule. Histories
can skip still-running rows. A second problem is that the window starts
halfway through a block: a first switch can cross a large accumulated
distance, even if each level moves slowly. A third is a noisy timestamp
around one center. The following are diagnostics, not new confirmation.

1. On the observed forward and reverse masks separate targets with seven
   consecutive eligible positions in block order from all others. Compare
   the same mean log scores on each subset and report counts by date.
   For each window also predict using known index parity instead of
   alternating among selected rows. For each transition use the last
   observed lag at the same block parity, scale s times square root of
   half the index difference. When absent use latest at 8s. As before
   average joint densities across s. This approximation assumes a
   square-root scaling for sums of t increments.
2. A rival with no alternating state: observations are independent normal
   readings of one fixed unknown level, prior flat on location and inverse
   variance density proportional to 1/variance. Thus the predictive law
   after six is t5 centered on the mean with scale sample SD times
   sqrt(7/6). Abstain for zero SD and give its count. A second,
   drift-tolerant version fits intercept and slope on the six visible
   start times (seconds) with flat coefficient prior and same variance
   prior. Predict at target visible start, t4, regression residual SD
   times sqrt(1+1/6+(target-mean time)^2/sum centered times squared).
   Show differences to Flexible including each date deletion. No
   selection of models or change to primary decision.
3. Generate strict alternation again, compare matched panels with all
   histories replaced by the six immediately preceding positions. This
   changes the information set, sometimes admitting unfinished series,
   so use only as a synthetic diagnostic. Compare forward passes on
   original and consecutive masks in the same panel, including discordant
   counts. Also check Gaussian independent noise alone (unit SD) and a
   two-valued recording error: one random walk as in the plan, plus
   independent offsets of either +4 or -4 ms with equal probabilities.
   At least 20,000 panels per condition. No empirical error rates inferred.
