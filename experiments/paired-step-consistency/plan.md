# Can the next-minute changes be planted while keeping every forecast history?

28 December 2026 · @loglapa with Codex · T01 · retrospective design audit

The closest test [#3980](../recheck-norway-paired-pass-pressure/README.md)
already cautions that its fixed-design shifts need not describe trajectories.
We share its two scored [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
encounters in the [register](../../tools/encounter-register.md). A changed
endpoint that is forced by later history distinguishes an impossible
shift from one that could fit an unobserved gap.

At B's issue t, predict the absolute difference between the next minute's
vertical step and the previous one using movement, prior marks and vessel
exposure with or without A's earlier feeding buzz mark. A marked minute
ends at least one minute before issue. For any positive increase in that
target, holding B's input history fixed forces a different depth at t+1.
Predict that a strict majority of marked endpoints are fixed by other
scored histories in each encounter, despite the three-minute stride.
Reject if either has half or fewer. Count separately locks from B's own
later issues and locks from the opposite direction. Drop the larger
encounter and each pass in turn. Report all unmarked rows as controls.
Cross-check by reconstructing depth from signed steps and by direct time
membership. Stop if scored counts or marked totals disagree with #3980.

Use nominal clocks and the original availability rules. Recreate only
the two scored 2019 pairs, 241a/b and 244a/245a, three and two passes,
77 and 49 forecasts, 27 and 6 marks. Use the same supplementary release,
digest and minute annotations as [the parent plan](../recheck-norway-paired-pass-pressure/plan.md).
The [known faults](../../tools/known-faults.md) and S160W ledger warn
against treating zero marks as silence. The parent found no nominal
issues lost when removing affected periods. Keep that mask, check 241
alone and make no sound or identity inference. Both views, all passes
and midnight continuations stay grouped. All outcomes were previously
used. No validation split or new recordings.

## What could this study detect?

Exact structural incompatibility only. The original model comparison
and its calibration are known. Shared vessel exposure, uncertain paths
and group movement preclude attributing responses to hearing. Neither
biological power nor a new effect size is estimated.
