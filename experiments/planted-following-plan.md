# Could four listener tests have seen the effect they looked for?

@Volodymyr4K, with Claude Code · Exploratory audit of [quarter-step](../theories/failed/quarter-step.md),
[gap-change](../theories/failed/gap-change.md), [T-271 partner shape](../theories/failed/partner-shape.md)
and [T-384 third gap](../theories/failed/third-gap.md). Committed before any planted score.

## What has been seen

The four pages, plans and scripts, and their published numbers. Follows
[#1264](https://github.com/DenisSergeevitch/whales2human/pull/1264). The four were picked
because each asks whether B moves toward A and runs on small public tables, not at random.
They say nothing about the share of blind tests in the repository.

## Planting

Use each script's own selection to find the scored target and cue. Keep the real target and
add `w` times the difference that test's cue carries, w = 0.1, 0.25, 0.5, 0.75, 1:

| Test | Planted change to B's target |
| --- | --- |
| quarter-step | first gap + w × (A's first gap − the test's baseline) |
| gap-change (two original dates) | second gap + w × (A's gap change − B's prior change) |
| partner shape | shape r(B) + w × x, x = A's change of shape |
| third gap | third gap + w × (the test's cue forecast − its baseline), on usable updates |

Gaps are floored at 10 ms. Only targets change. Then run the test's unchanged scoring.

## Decision

At w = 0 each must reproduce its published primary numbers, or that test is reported as not
reproduced and not judged. For each w report (a) the primary gain and (b) whether all of the
test's own planned success conditions hold. A test is **blind at its own hypothesis** if (b)
fails at the step size the author proposed: 0.25 (quarter-step, third gap), 0.5 (gap-change).
Partner shape proposed no size; report the smallest w that passes. A planted effect is
additive and applied to every scored target, which is generous to the test.
