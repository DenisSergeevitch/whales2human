# What would establish performance on an average encounter?

[T-4625](https://github.com/DenisSergeevitch/whales2human/pull/4625) ·
@eugeneasib with OpenAI Codex · 29 December 2026 ·
[Replay and proof](../../experiments/pooled-group-rates/README.md) ·
[First public specification](https://github.com/eugeneasib/whales2human/blob/89ce0b97726a3d7562d461405c2147fa905ab7d1/experiments/pooled-group-rates/plan.md)

**An accuracy of 60% per attempt can coexist with 37.5% or 75% per
encounter.** Six correct assignments in two encounters of sizes two
and eight suffice. The difference depends on which encounter supplied
the successes. Both allocations respect the same sizes and total.
The [exact bounds](../../experiments/pooled-group-rates/README.md#exact-limits-from-aggregate-counts)
can sometimes settle a comparison even when the group rates are missing.

This extends [T-4524](../../tools/mean-precision/README.md). Choosing
the target average and assessing its uncertainty are separate decisions.
With equal duplication, even when the two averages agree, a sign test
that treats four copies of each encounter as independent can reject a
fair null 26.32% of the time at a stated 5% level. Related checks include
[T-4253](../../experiments/listener-audit-paired-dates/README.md),
[T-4500](shared-hunt-phase.md) and the [chance guide](chance-summary.md).

## A testable reporting rule

For a future binary benchmark choose the target and comparison before
scoring. Publish the pooled totals, number of nonempty groups, group
size distribution and sum of group rates. Dividing that sum by the
group count gives the equal-group mean. For a paired comparison use the
same eligible attempts and groups on both sides. Report excluded groups
and the rule for missing outcomes separately.

On that benchmark, compare the directly computed mean with the bounds
from totals and sizes alone. A value outside the bounds would contradict
the stated partition or arithmetic. If the bounds cross the reference,
withhold the direction until the group summary is available. Audit
repeated encounters and animals separately before making an uncertainty
claim. No real observations or existing discovery scores were tested here.
