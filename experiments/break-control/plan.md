# Does the second list add anything beyond a break on B?

25 December 2026 · @alexalexalex333000-ctrl with Codex · exploratory audit

[Closest #2612](../../theories/failed/shared-effort.md) found 20/26
falls below B's recent median after regular clicks listed on both tags.
But naming B requires a pace break on B. On the very same sw19_241a/b
encounter as #2612, [#1338](../../theories/current/click-maker.md)
and [#1372](../../theories/failed/sonar-clearance.md), a distinctive
two-list forecast should beat a B-only **break** control even after
subtracting the prior trend. A comparison with continuous rhythm
instead can miss selection by that break. [#2413](../../theories/failed/restart-tilt.md)
tested restarts on the other list and tilt on other dates.

## What could this study detect?

This audit can establish whether the apparent fall is specific to the
joint match in these records under a missing control. All 26 target
outcomes and previous comparisons are public and seen. No new scores
or selection of controls yet. Norway 29–30 August 2019 including all
views and analyses of this deployment is one spent group. No fitting,
holdout or independent date. Removing that group leaves zero. There
is no power here to establish or exclude a listener effect across
encounters. No interpretation of absence, no progress check. Use one
stroke per minute as a descriptive margin, the smallest whole step in
the parent forecast, not an estimate of animal sensitivity.

## Freeze the opportunities

Use the [parent plan](../shared-effort/plan.md) unchanged for input
hashes, filters, pressure clock, five-mark matches, groups, first-edge
role, coverage, duplicate handling, forecast starts k and 600 s blocks.
Rebuild all 50 groups and require the same 26 (run, A, B row) locators.
[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
clall.txt and [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
Supplementary_data.Rdata only. No raw redistribution.
Recheck the prefix at k with later clicks and target counts removed.
These are provisional A and B. Echoes, list editing, missed detections,
a third caller and relative clock error all compete. Neither direct
arrival nor independent processing follows from listing a pattern twice.
Keep nominal A-first as a subset. No tuning to arrival order.

For each event take t at the first paired B mark. Use as reference h
the last complete B minute ending strictly before t minus 3 seconds
(the search radius). Require h and h−1 on B, A's most recent start
at or before B's h within 60 s. Record B depth at h, its change from
h−1, A depth at that A start, B count at h and its change from h−1.
Match on the sign of that depth change and the combined baseline flag
(both B starts and that A start in fitBool_baseline). Do not use any
outcome or movement between h and k to find a control.

Search the same B within 3600 s either side of t for first marks of
five consecutive clicks (four gaps >0.198 s, allowing matching tolerance).
At each start define g as log(previous gap / median of first three
following gaps), p as that median. Compare two pools separately.

* Break requires |g| >0.2 with same sign as the real g.
* Continuous rhythm requires |g| <0.1. Intermediate cases abstain.

Use B's first minute start at or after the candidate plus the real
event's time from t to the later 12th mark plus 10 s, carrying over the
same confirmation wait. Require fifth mark strictly before issue,
previous gap available and same h coverage as above. Exclude candidate
starts within 120 s inclusive of **any** B mark in any five-mark
cross-list match (even below 12). This retrospective screen removes
nearby matches, never guarantees no sound. Do not select by target
state. Permit reuse. Minimize summed absolute differences in B depth
/100 m, B depth change /20 m, A depth /200 m, B last count /2,
B count change /2, log p /0.2, issue lag /30 s, and for breaks only
g /1. Tie by smaller absolute time difference then earlier mark.
Report distinct target minutes, unmatched, balance and all decisions.

## Comparison

For all triplets let D be count at k minus count at h and P count at
h minus count at h−1. Use mean D(real) minus D(break), and separately
minus D(continuous). Show falls, ties, misses and analogous P contrasts.
Predict B's k from h, with and without subtracting one stroke (floor
at zero). Report mean reduction in absolute error in all three arms.
A **distinctive** decline needs ≥12 triplets, ≥4 blocks and both
directions, a real-minus-break contrast ≤−1 stroke, still ≤−1 after
subtracting the corresponding P contrast, and a positive forecast gain
larger than at breaks. Otherwise retire that descriptive specificity
rule if supported, abstain if too few. Require negative D contrasts
versus breaks after omitting each block, in each direction, among A-first,
among triplets with all h−1 through k B states non-Surface (retrospective
reliability check), and with closer acoustic balance (break g within
1 log unit and p within a factor 1.5). Missing or failed guards after
passing the main test are inconclusive. Continuous controls diagnose
how much the comparison changes. Report the omission range, no
independent-trial intervals. Do not turn a failure into evidence for
a cause. Check the matching and changes a second way.

Run `python -I experiments/break-control/run.py CLALL RDATA` from root.
Keep only derived differences, aggregate diagnostics and row locators.
