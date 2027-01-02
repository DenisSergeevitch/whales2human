# Does one curve fit the individual click delays inside each series?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Post-score diagnostic.** The [median check](anchor-plan.md) permits
strict alternation in all 45 blocks. That check uses one number per
link. In a later independent calculation on the same 455 links we
tried applying its error budget to every matched click. The pilot
already found **46 of 454 scored links**, in 20 blocks, that cannot
fit even alone, including three of the five influential links. At
1 ms error only 25 blocks fit alternating paths. The pilot also tried
using just the first matched click as the lag, then moving its time
index to that click. Both left all 45 compatible. These observations
motivated the following additional comparison. No new recordings.

## Freeze before checking the wider bound

Keep every maximum ordered matching from the 5 ms strip, with at
least three matches, and **one choice of matching per link**. Keep
the original block order by mean listed start. Fix the path by the
link's odd or even position, never by click number. All matches in
one linked series must use that same path. The one unscored link
keeps its position but supplies no timing constraint.

For each match use its own midpoint in seconds on the two tag clocks
and second minus first click time in milliseconds. For any pair on
one path require absolute delay difference ≤ 2E + 6 times the
absolute midpoint difference in seconds. No interpolation through
unmatched clicks required. Use E = 1 ms and **E = 2.5 ms** per
matched click. The wider allowance necessarily fits any selected
matching in isolation since 2E covers the full strip. We predict it
will also allow at least one joint choice under strict alternation
in every block. A single incompatible block defeats this prediction.

Report within-link failures, one-path and strict fits for at least
one and for all combinations, and the smallest E required for strict
alternation across all blocks, for best and worst matching choices.
Check independently by propagating feasible intervals in click time
order. Keep both outcomes even if they disagree with the prediction.
Treat a link failing by itself as a failure of the measurement model.
Partial matching, common marks, timing error and real path changes
can all affect the answer. These are stress settings on reused
annotations, without calibrated per-click uncertainty or identified
sources.
