# Removing a line leaves little evidence about interior order

The [planned check](trend-plan.md) fell short on coverage. Detrended interiors scored .5556 against .5477 for reversed candidates across five dates, above half and reversal after each omission. Only **37 of 615 queries on three dates** could distinguish order this way. The plan required four dates with longer codas.

| Input | Removed | Credit | Reversed | Above half and reversal after every date omission |
|---|---|---:|---:|---|
| Full | Mean | .592872 | .549770 | No |
| Full | Line | .587322 | .535659 | Yes |
| Interior | Mean | .578812 | .515759 | Yes |
| Interior | Line | .555577 | .547707 | Yes |

All four comparisons use the [same roster](plan.md) of 34,568 rival comparisons. Removing sw133 leaves the full mean comparison at .532757 against .541380 and the full line comparison at .536236 against .496830. The latter is a sensitivity check. The original prediction still fails.

## Why length matters

For 578 five-click queries the interior has three entries. Removing a line leaves residuals proportional to (1, −2, 1). Reversal has no effect, though curvature can help distinguish rivals. No four-click query had a rival. With six or more clicks the detrended interior scored .773892 against .503178. Of 118 comparisons, 110 came from sw090. Each of sw091 and sw119 contributed just four comparisons, yet each date has equal weight. Repeated links and the two directions cannot provide independent replication.

Use `python3 -IB experiments/ipi-trace/trend.py S19A/retagged.csv`. An optional second argument locates [trace.py](trace.py), which verifies both inputs and supplies links and rivals. Credit @lemonleks for [#3074](../../tools/coda-pairs.md) and the [S19A source](../../SOURCES.md#s19a-retagged-deployment). The full partner means still determine eligibility. Fit on retained clicks only. Integer residuals use a common positive scale within length, so comparing sums gives exact mean absolute distance order. Half-credit ties and all hierarchical averages use fractions before display. [Counts](trend.csv) include both directions and each omission. Timing-based selection and shared annotations remain possible explanations. The comparisons require knowing the linked partner and cannot identify callers.
