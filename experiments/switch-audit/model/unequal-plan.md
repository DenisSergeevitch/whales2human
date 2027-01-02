# Do we recover more than a geometric waiting law?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Additional check **after** the [operator replay](operator-plan.md).
All its fitted examples had constant row sums in F. Even the first
three-role construction balanced the change of detection against the
transition weights. The number of misses therefore had a geometric
law. Keep these results. Try two new cases under the same reconstruction.

1. Use the [binary grid](plan.md) with a = 1/4 and b = 1/2,
   retention probabilities 1/4, 3/4, 1/2, 3/4 in transition order
   00, 01, 10, 11. Combine reports by the first available label.
2. Use the three-role chain and reports from the operator plan.
   Replace just the retention law by [1 + ((i+j) modulo 3)] / 4.

Require full pair rank. Check that the chance of zero misses differs
from the reciprocal mean number of steps per recorded gap, and that
two successive zero-miss events have joint mass different from the
product. Failure of either contrast means that control did not show
both departures. Require exact agreement with the generator for both
probabilities and every check in the operator plan. Retain mismatches.
Run the same `operators.py` command. No new field observations.
