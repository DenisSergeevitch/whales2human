# Does #2333 withhold suggestions outside the enrolled roster?

Local exploratory work for @alitsvin by Codex. [#2333](https://github.com/DenisSergeevitch/whales2human/pull/2333)
tests a fixed half-separation gate on clear names only. Prior local
calffull (0e5ddc452) found 81/160 pooled suggestions outside both
possible IDs using #1275 with a different gallery. This tests #2333
on the same five pooled dates (2008 May 5, 2009 Feb 11, 2010 Feb 12,
Mar 3 and Mar 4), keeping the gallery identical before and after the
gate. No independent replication, verified caller, listener, action
or age claim. Supplied unit and type are retrospective.

Repeat the corrected [#1950](caller-truth-screen.md) join on verified
S24G and S01. Date from Excel epoch 1899-12-30, click count, duration
and all nine ICIs rounded to four decimals. Require all 160 pooled
6070/6068 rows to link singly and distinctly. Separate 146 zero-ID
and 14 previously visible. Use S01 types even if S24G disagrees.
Apply [#1201 load](id_verification.py) 2005–10 screen, waiving only
the single-name requirement for pooled queries. Unit single letter,
nonempty non-noise type, 3–10 clicks, positive gaps and duration, drop
all same-day duplicate gap tuples including unnamed copies. Count
ineligible pooled queries as withheld. Train on earlier dates only
with four-digit nonzero IDs, never pooled queries or zero IDs.

For each completed query consider only same unit, type and click count.
Require two or more IDs with at least one previous date. Average
normalized gaps (each divided by sum) within day then across days
per ID. Baseline nearest Euclidean withhold ties. Issue #2333 only
when closest distance is strictly below half that template's nearest
rival distance. Replay scalar duration in seconds identically. No
threshold tuning. Verify named outputs against #2333's full call table.

Count earlier support, issued, correct and incorrect for pooled cases
(all suggestions wrong for either possible ID) and named controls on
identical day, unit, type and click count. Report common support and
returns separately. Compare fraction of pooled offers retained versus
fraction of correct named offers retained, pooled and weighting named
cell rates by pooled baseline offers on cells having correct controls.
Omit each query date holding history fixed. Require strictly higher
correct retention under both weights through each omission and no
more than #2333's 10% false naming among supported pooled calls for
a promising screen. Missing support is inconclusive. The pooled pair
cannot reach the original three-ID minimum. All results descriptive.
Run ../inputs/env/bin/python -IB experiments/id_calfreject.py ../inputs
../research-id-fourblind/experiments/id-fourblind-calls.csv
