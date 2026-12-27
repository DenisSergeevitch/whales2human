# Do the models put starts in the right places?

25 December 2026 · final post-score check. The [May gains](starts.txt)
are positive under both training versions on both dates, including every
single-clip deletion in the two-date mean. Home checks fail. The May
clips have 45 starts in 53 forecasts. A model can win by changing the
expected number alone. Separate two parts of the **same** R probability.

For each May clip with n issues and k starts, compute the probability
assigned by each model to exactly k starts in n trials with the frozen
probabilities. Use the coefficient of t^k in the product of (1−p_i+p_i t).
Then divide the assigned probability of the observed pattern by this count
probability. The quotient scores the locations given k and cancels any
constant shift of all logits in that clip. It equals one when k=0 or n.
This is an algebraic decomposition of the product forecast. It requires
no assumption that the real events are independent.

Report the two log2 gains summed within each date divided by all its
issues and averaged across dates. Check each May clip by enumerating all
patterns with the observed count. Also show the total ordinary loss
of each forecast, target rate, mean predicted rate, sign slope, number
of mixed clips, ties and pooled start counts by direction. Repeat the
decomposition in the home panel by (tag, REC, Bout) with the original
equal group weighting, for both versions with and without motion.
Require both dates to improve locations under both training versions
to suggest any within-clip gain. No new decision or model selection.
