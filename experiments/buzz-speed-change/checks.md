# T-1553 · What could overturn the loss?

The [plan](plan.md) at `51389674e` preceded scoring. On the original
[S101B](../../SOURCES.md#s101b-buzz-tables) marks the adjustment raised
mean squared error from .016240116 to .016622819 on 199 and .014042981
to .014097994 on 182. It helped 131 of 311 cases. The independent
calculation agreed on all 429 scored pairs including 186. The planned
rule fails. No change to that verdict or to the coefficient.

## Additional checks chosen after those scores

1. **Short pursuits.** We lost 55 of 280 issued forecasts on 199 and
   one of 87 on 182. Could even the most favorable completion of the
   missing outcomes clear the 2% threshold? Keep the original training
   fits frozen. For every missing target y allow *any* y ≥ 0 and maximize
   0.98(c−y)² − (a−y)², where c is context and a the adjusted prediction.
   Its vertex is (a−0.98c)/0.02, clipped below at zero. Average these
   margins with the observed margins over all issued rows, equally by
   B tag. A negative maximum rules out rescue by filling in these rows
   alone. A positive one need not be attainable biologically. Report
   attrition by the actual direction of the update, split at training
   mean Q, in addition to the random-order reference Q=1.
2. **Distant training data.** Repeat 199 and 182 in both directions
   without 186 anywhere, even in training. Keep features and penalty.
3. **Marks and attachment.** On the original scores, drop uses of
   either mark starting within one second of another tag's mark.
   Separately drop forecasts within five minutes of either joint edge
   (require A onset and end of B bin nine inside the narrower span).
   Show prior motion by update direction. Hide later marks, bins and
   the eventual B end before recomputing the decision.

These are sensitivity checks on the same deployments. They cannot
supply direct arrivals, verified wear intervals or fresh encounters.
