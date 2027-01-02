2026-12-26 · @dKosarevsky with Codex · exploratory reuse of
[S05](../../SOURCES.md#s05-birth-encounter), one Dominica birth on
July 8, 2023. All 17 recordings of supplement 1 are a single group.
Saw #1985's 11 openers, #159 attribution warning and workbook headers.
No new split. Check SHA-256 b186685bc3d0eee0c188c21e47a23f57044bf6b973e6759e2e2777db8ddf4625.
Use worksheet 1, rows 3 onward, Recording, TfS seconds and positive
ICI1–39 in column order. Sort within Recording by TfS then row.
As in [#1985](../../experiments/long-hello/plan-5.md) split at
successive start gaps strictly over 60 s. Already saw #3660 on
the opposite side of the same 12 internal gaps, including run
lengths and opening pairs. No joins across recordings. No caller
assignment from SegmentWhale. This concerns the next annotated
onset from any role, never verified acoustic silence or a listener
dropping out.

# Does the group space out the last few starts before a break?

[#1607](../../theories/failed/last-word.md) tested within-call
features elsewhere. [#2499](../../theories/current/goodbye-control.md)
notes the risk of missing group endings. At each onset starting
with position four, a longer span of the last three start gaps
predicts a longer upcoming gap. Ask whether it distinguishes the
last onset before an internal gap >60 s from a nearby earlier
onset better than simply using the last start gap. A lone missed
mark could generate a long interval. Also score the median of
the three to resist a single long gap.

Within every Recording use every run except the last (right
censored), including its first run. Require >=7 onsets. Compare
the final onset to the onset three positions earlier for each
score (two adjacent nonoverlapping triples of gaps, sharing one
endpoint). No future interval enters either predictor. Score 1
if higher at the end, 0.5 tie, 0 otherwise. One vote per run.
Show each pair and each Recording omission. As a location control
score the same comparison ending one onset earlier where possible
(>=8 marks), also restrict the original comparison to those runs.
A continuing slowdown or gradual thinning may also win there.
As a coverage sensitivity delete the penultimate onset of each
eligible run, recompute its final six gaps without re-splitting
and omit runs left too short. This simulates one missed annotation,
not recovery of any actual missing calls.

## What could this study detect?

One independent encounter, zero after removing it. Replication
is impossible here. For a useful local ranking require at least
90% wins (a strong warning before a rare gap), >=8 scored pairs,
more wins than the single gap and earlier control on comparable
sets, and >50% after any segment omission. Even just 9 wins in
10 independent untied pairs would occur with probability 0.01074
at chance, 0.37581 at 80% and 0.14931 at 70% true wins (binomial
upper tail). Those are illustrations, not power for dependent
runs or the full rule. Restrict to a descriptive timing audit.
Retire the added value here if span does no better than last
gap with >=8 comparisons, other misses inconclusive. No biological
exclusion. Verify separately. Run python3 -I experiments/gap-farewell/run.py FILE.

## 2026-12-26 · After scoring the planned deletion

All three scores won 6/11, rising to 8, 9 and 10 after deleting
only the penultimate onset. Test whether unequal thinning alone
can create this warning. In the same runs with >=9 onsets take
the final nine, index backwards from 0 at the final onset.
Drop positions 1 and 5, so both comparison windows span four
original intervals reduced to three, each merging the last two.
Also drop only 1 (original sensitivity) and only 4 (merge just
the final two of the earlier window while keeping the final
three intervals intact). Recompute on the final seven retained
starts. No change to decision. Also report relative frequencies
of exact untied 10 or more wins in 11 fair independent pairs as
an illustration only, no test of real independence.
