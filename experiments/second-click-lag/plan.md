# Does the later voice shorten its opening when it joins later?

27 December 2026 - @ivanbaluta - exploratory, before scoring

At B's first mark, while A has only one mark, forecast the delay to B's
second. Equal tempos preserve a lag. Closing it requires different gaps.
We predict that an extra 100 ms of starting lag shortens B's first gap
by 25 ms after recent pace and activity. This fixed partial correction
is a simple bet between equal pace and complete catch-up, not a fitted
reaction time. A group rhythm or different coda choices could do it too.

[First-gap agreement](https://github.com/DenisSergeevitch/whales2human/pull/3770)
selected like completed types. [T-1703](../../theories/failed/second-click-delay.md)
moved the earlier caller's click. [Quarter step](../../theories/failed/quarter-step.md)
waited for A's second click. Here B starts before that mark on the same
recorder. We could see a lag effect without hearing a completed A gap.
We share Dominica dates with all three projects or their development
work and [our timing study](https://github.com/DenisSergeevitch/whales2human/pull/3783).
The [joining and pause](../../theories/current/shared-rhythm.md) questions
stay closed. We condition on a listed start. We do not identify a whale,
arrival, response, biological clock or intent.

## Data, views and prior access

Use the pinned [S19A and S01 files](../count-roles/plan.md#inputs-and-split)
from the Dominica Sperm Whale Project. Assayag, Gero, Paradise and Diamant
prepared [S19A](../../SOURCES.md#s19a-retagged-deployment), Sharma et al.
and Project CETI [S01](../../SOURCES.md#s01-dominica-dialogues).
Check SHA-256 before parsing. No source rows in the contribution.
Separate table terms unclear. Use S01 only for section names.

- `retag.csv` 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856
- `dialogues.csv` 1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2

Single views from [#1806](../after-overlap/plan.md), seconds on tag
from [deployment limits](../behaviour-labels/deployments.csv).
All other channels, exports and partial dates are excluded. Group nearby
dates as in [#3135](../recheck-second-click-motion-onset/plan.md), also
holding the two FORK views together per [wearers](../labels-use/clock.csv).
Names and boundaries are fallible. Other animals may recur.

| Date | Tag | Group | On inclusive | Off exclusive | Raw issues |
| --- | --- | --- | ---: | ---: | ---: |
| 2014-04-16 | sw106a | 106 | 9925 | 30598 | 2 |
| 2014-04-24 | sw114b | 114 | 0 | 23339 | 0 |
| 2014-04-29 | sw119a | 119 | 697 | 33363 | 1 |
| 2015-03-02 | sw061b | 061 | 0 | 26738 | 52 |
| 2015-03-19 | sw078a | FORK | 0 | 35538 | 9 |
| 2015-03-26 | sw085a | FORK | 0 | 34153 | 15 |
| 2015-03-31 | sw090a | 090 | 0 | 36851 | 13 |
| 2015-04-01 | sw091b | 090 | 5373 | 29500 | 5 |
| 2015-04-07 | sw097a | 097 | 0 | 23060 | 1 |
| 2015-04-10 | sw100b | 097 | 0 | 33917 | 5 |
| 2016-04-12 | sw103a | 103 | 0 | 22118 | 7 |
| 2016-04-24 | sw115b | 115 | 0 | 2908 | 1 |
| 2016-05-13 | sw134a | 134 | 0 | 13194 | 1 |

All dates were studied. Earlier work exposed some gaps. A feasibility
count on literal REC gave 284 close starts, 119 before a listed A second
and 112 with B history. No catch-up score or second-click convergence
count inspected for this plan. No fresh data or reservation.

## Selection and clock

Decimal seconds for thresholds. Treat a gap as visible at time u if
0 < ICI1 <= 1 s and TsTo + ICI1 <= u. Header line 1. Sort by TsTo then
line inside (Tag, REC, Bout), including unlabelled rows. Recount literal
REC first. For all analysis restore sw061b00 before grouping as in
[#3092](../count-roles/plan.md), replacing that REC by the unique S01
REC starting sw061b at equal decimal TsTo. Abort on unresolved sections.

1. Adjacent A (Focal 0.0) and B (1.0), starts s and t unique in block,
   .003 < t - s <= 1 s. No visible A second at t. At that instant set
   L = 1000(t - s) ms. A could pool multiple sources.
2. P is the last B strictly before s, unique start at least s - 60,
   with first gap p visible by s. Take the last A before s within 60 s.
   Use its first gap a if visible by s, else p. Count starts of each
   role in [s - 30, s). Features end here. No current coda types.
3. Outcome y is B's first interval in ms if 0 < ICI1 <= 1 s. Missing
   outcomes are not silence. Require the same validity for A's gap x
   for the paired comparison. Report this broad score before quality cuts.
4. Primary offline quality screen, first failure only. For A and B
   require 2 to 41 listed clicks and all nClicks - 1 gaps in (0,1] s.
   Require P start through the last of A and B inside tag limits. Drop
   A and B if any two of their marks across voices are within 3 ms
   inclusive, or equal counts and range of corresponding signed click
   delays <= 2 ms (possible copy). Adapted from #3770 and the
   [shared click warning](../../tools/known-faults.csv). The screen uses
   later data and can itself remove close second clicks. This is a
   conditional retrospective score. Missing starts, echoes, true speaker
   identity and propagation remain unresolved.

## Two forecasts and a reference

Hold out one whole group. For each test case find the five closest
training cases (or all if fewer), ties by B file line. Distance is
|p-p'| + |a-a'| in ms plus 10 times the sum of the two absolute differences
in role counts. This puts one start on the scale of a small timing change.
No tuning. Reference repeats p. History H = p + median of y' - p'
among the neighbors. Catch-up C = H - 0.25(L - median neighbor L).
Center within the same histories so a constant shift cannot stand in for
an effect of lag. Clip each final prediction to [0,1000] ms after all
arithmetic. Medians average both middle values. Score absolute error,
average rows within held group, then groups equally. Report H minus C
loss, positive for improvement. Refit after dropping each group, especially
2 March. Also score the first primary case per block in time with all
folds rebuilt. Give an exact fraction of all group sign flips with gain
at least observed as a sensitivity summary, not a calibrated p-value.

Report actual absolute separation |L+y-x| versus L, including strict
reductions, ties and order reversals. Eligibility favors long x at large
L. To break the link, within each tag pair primary cases from distinct
blocks with |p-p'| <= 30 ms. Sort edges by that difference then smaller
and larger B line. Greedily take unused endpoints. Exchange y within
each pair, leaving contexts, A and times fixed. Compare actual and swapped
mean second separation on identical rows, equally weighting groups.
No unmatched rows in this control. This is descriptive, not a random null.

## Decision and sensitivity

Need at least five primary groups and 30 scored forecasts. C must reduce
both H and repeat errors by at least 5% as in #3783. With support, missing
either margin retires this specific forecast. To call a candidate also
require a gain over H in a strict majority of groups, every group deletion,
the broad and first-per-block analyses, and smaller actual than swapped
distance on at least ten matched pairs across three groups. Other outcomes
are unresolved. No exclusion of a biological effect or change to progress.

Before scoring, test forecast sensitivity on 200 synthetic panels per
setting with Python 3.12 random.Random(27122026), ordered by the table
above, using raw issue counts. These are hypothetical eligible rows.
One panel per draw shared across slopes 0, 0.25, 0.5 (in that order).
Draw Gaussian group shifts SD 10 ms at first group occurrence with rows.
For each row draw p and a independently uniform integer 150..300 ms,
two counts each integer 0..5, L integer 5..180, x integer 190..310,
then Gaussian noise SD 25 ms, all inclusive integer ranges. One block per
row. Set y = clip(p + group shift + noise - slope*(L-92.5), 1, 1000).
Repeat without 2 March. Count 5% passes against both rivals and majority
wins jointly. This checks the prediction screen only, not power of the
whole design, the selection process or rare copying. No biological
negative result will be drawn even if the forecast fails. Verify the key
errors independently and check that censoring later clicks keeps issuance
and forecast features fixed.
