# T-497 · Additional checks after the first score

The [original plan](switch-flag-plan.md) gave 14/18 SS and 1/75 RR
on transitions with at least one endpoint outside PR 479. Only one
date had both classes. The other analyst obtained the same result
with an integer clock implementation, pointed out the selection
constraint (exactly one old endpoint precludes RR) and counted nine
opposite signs among the 40 SS in the full comparison. Eight flank
the same four suspicious measurements already described in PR 479.
Keep the original signed test and its verdict. Show the sign breakdown
and separately omit **all five** previously identified late B calls
(A rows 2724, 2726, 2728, 2730, 2734), without rejoining neighbors.
These are retrospective diagnostics.

Before examining within-call outcomes, check the same flag on a
negative control without any role labels. Use all 301 eligible links,
one per coda. Require at least six declared clicks and the first and
last three original IPI positions valid on both recorders. No filling
or skipping. Compare medians of the first and last three, then repeat
with positions 1,3,5 vs 2,4,6 as a separate check. Show counts,
missingness and flagged lines. Any hit challenges treating the flag
as unique to a boundary if a marked coda really has one source.
Shorter summaries are noisier. Zero hits would not establish identity.

Also check consistency across the annotated boundary with no shared
pulse fields. For each fully scored neighboring pair with all six
positions available in both calls and on both tags, compare first
three to first three and last three to last three. Report same-sign
repeat of any opening flag separately for SS and RR. Report missing
coverage. This cannot tune the original decision or supply new dates.

## Short-coda follow-up after checking coverage

The six-click requirement left 24 within-coda checks, no flags, and
only seven RR and **no** SS for the boundary comparison. To diagnose
whether evidence is confined to part of shorter calls, use the first
two and last two fields in codas with at least four clicks. This uses
the two-field idea from [PR 192](../theories/failed/pulse-repeat.md).
It is a different, noisier estimator, not a rescue of the primary test.
Leave 0.10 ms and the shared direction fixed. No overlap in the fields.
Report the within-coda control, count opening flags and how many
persist at the end with the same sign, by SS/RR for all and the primary
subset. Also show how often both parts agree with a full-coda flag,
on its original annotated class. No more field splits.

For the single unexpected RR, report the change in start-time offset
between tags (B minus A) and the range of offsets across the aligned
clicks of each coda. Compare with all primary SS and RR via median
absolute change in start offset. These are diagnostics for path and
timing changes only. Two unsynchronized tags, uncertain direct paths
and possible source movement do not identify a whale.
