# T-1173 · Can the same buzz explain two forecasts?

After the [planned score](buzz-travel-order-plan.md), before grouping
successive decisions. No fresh dates. The primary run at 408213e36
scored 634 windows. Loss was .684801 for B, .693719 for both histories
and .702224 with order. Only pair 255 improved against both histories,
and even there B alone won. Keeping the first disjoint windows left
172 decisions and cost .002631 nats. Keep the failed verdict.

Two adjacent forecasts can use the very same positive minute of
A (010 gives 01 followed by 10). They predict that **one particular
minute on B** has less vertical movement than both its neighbours.
Does the shared minute stand out? Count strict troughs and peaks.
For the mirror sequence 101, which shares a zero, the predicted
middle step is a peak. Tabulate both patterns separately, by pair
and combined. Report unique positive A minutes. Compare the signed
excess expected by each model with the observed excess. With no
target ties, trough minus peak is y(first) − y(second), so predicted
differences can be summed without assuming independence. Reverse
the sign for 101. This is a retrospective consistency check because
the second forecast sees the first step. No joint probability or
new response forecast. Audit the influence of reuse by retaining only
positive minutes represented once, scoring with the same fits.

Finally check whether adding the identical log odds shift directly
to B alone could remove the cost of including A's motion. Calculate
the loss derivative at weight zero. No revised threshold or new test.
