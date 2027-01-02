# T-4478 · Can successive incoming clicks each postpone the same pending click?

28 December 2026 · [#4478](https://github.com/DenisSergeevitch/whales2human/pull/4478) ·
Performed by: @weals-theater with OpenAI Codex

**Both predictions failed.** At a 100 ms processing time and a 100 ms
compulsory delay, allowing one correction of up to 36 ms either way
per incoming train, both delay rules need **26 inactive incoming
marks**. Counting the incoming onset alone needs seven. Allow the
processing time to vary across models and corrections within each
train, and the contradictions can be confined to **one encounter
group**. We predicted at least three.

A second way out is to insert unmarked wearer clicks. In the
first setting, one insertion brings the minimum from 26 inactive
marks down to 24, and 25 insertions can remove the entire conflict.
With one unknown processing time common to all encounters, as few
as **three** insertions can do it. These are sharp possibilities on
the chosen timelines, with no evidence that any such click occurred.

[Pre-score plan](plan.md) · [Equations and sharpness](proof.md) ·
[Full results](results.txt) · [Retired predictions](../../theories/failed/click-holds.md)

## What is being tested?

[The guide](../../theories/current/shared-rhythm.md) calls for new
synchronized encounters before revisiting a behavioral forecast.
This is a different, exploratory **feasibility** question on reused
data. [The timing check by @yes-i-like-pina-coladas](../../theories/current/coda-in-progress.md) already showed
that a long universal response to an onset could fail. Their
[one-onset calculation](../coda-in-progress/clock-plan.md) informed
our timing scale. Our 102 pairs come from a different selection
rule. The matching number gives no new independence.

Suppose the wearer has just clicked and the next click is planned
at least 15 ms later. Each active arrival strictly after that
click triggers if it arrives at least **r** before the current
plan. The **sum** rule adds at least **D** to that plan. The
postponement may let another arrival intervene before the same
pending click. The **last** rule only requires the next click to
wait until at least r + D after the last trigger. The **one** rule
counts the external onset alone. Reset after each actual wearer
click. Do not infer a planned continuation after the last one.

An inactive mark is exempted from the rule. It might represent
a missed cue, mislabel, echo, irrelevant sound or a genuine
exception. The bounds count necessary exemptions if the rules are
otherwise exact. They cannot classify any particular sound.

## Selection

The [written rules and file hashes](plan.md#inputs-and-nomination)
apply to all 14 available S19A dates. No holdout. Select the first
view per date, as in [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974).
Use provisional deployment limits, the two clock cuts and
[the conservative cutoff for all roles](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254).
No conclusion about continued attachment follows from the limits.
The role labels are local. Other can pool multiple callers.

| Screen | Count |
| --- | ---: |
| Retagged rows across all views | 3,933 |
| Primary-view rows | 2,896 |
| Eligible primary wearer rows | 1,032 |
| Adjacent wearer then external pairs before quality checks | 648 |
| Pairs with both rows eligible | 586 |
| Entry after two or more wearer clicks, within the planned window | 128 |
| No shared marks within 5 ms inclusive | 102 |
| After excluding near-copied first two intervals | 102 |
| With a complete subsequent wearer gap | 73 |

One row exceeds the available gap fields. Its listed marks remain
in the shared-mark check. Extending its span through the reported
duration cannot remove a surviving mark, checked in the parser.
Using only the available marks for the isolation check also gives
the same 93 isolated pairs in a separate recount.

Those 73 continuations cover 205 gaps, 367 external marks in the
paired trains and nine groups. Some marks are too late to affect
a complete gap. The other 29 pairs contribute no opportunity.
Post-selection on mark quality and incomplete annotations can
change all these counts. A short fragment or actual stop may be
missing from the table entirely.

## Costs

Set D = 100 ms. Choose one r across the roster, either exactly
100 ms or any real value in [30,150] ms. Each external mark may
receive a correction. Apart from the zero row, the bound is ±36 ms
with the stated maximum spread within each train. Choices apply to
the whole train at once. Wearer marks stay fixed. Both main rules
give identical minima below, even after optimizing separately.

| Corrections | Inactive at fixed r | By group, positive counts only | Minimum inactive, free r | Minimum groups, free r | Minimum inactive, free r after deleting one group |
| --- | ---: | --- | ---: | ---: | ---: |
| Zero | 51 | 1, 2, 5, 9, 13, 21 | 20 | 5 | 13–20 |
| One per train | 26 | 1, 1, 3, 5, 7, 9 | 3 | 2 | 1–3 |
| Spread 5 ms | 25 | 1, 1, 3, 4, 7, 9 | 3 | 2 | 1–3 |
| Spread 72 ms | 18 | 1, 1, 2, 3, 4, 7 | 2 | 1 | 0–2 |

Group totals in this table are for the sum rule at fixed r.
Minima in the last three columns are computed separately.
Joining neighboring dates up to three days apart gives 11 clusters
and leaves these minimum numbers of affected groups unchanged.
The lower end of the deletion range reaches zero with full
flexibility. There is no sampling probability here.

**How sensitive is the comparison?** After optimizing corrections
separately, at D = 100 only one train ever distinguishes the sum
and last costs with any of the three nonzero allowances. Even
there the difference is one, on a set of r with total length
17.942 ms out of 120 ms. No train distinguishes them with zero
correction. This is a descriptive check after the failed predictions.
The width is neither a probability nor an estimate of processing time.
[Artificial timing cases](proof.md) separate all three rules.

At D = 50 with a single shift per train and fixed r, sum and last
each need three inactivities while one needs none. With free r,
all three minima vanish. At D = 15 the sum and last rules agree
throughout, as expected from the gap screen.

**Checks on the selection.** Of 93 isolated pairs, 67 continue.
With one correction per train the fixed-r cost falls from 26 to
25 and the free-r minimum stays at three. Of the 102 pairs, 26 have
another tag on that date. Ten have both trains linked on some
common other tag, **zero** meet the original two-view checks with
the roles reversed. The original two-view prediction is unavailable.

The [secondary timing check](external-plan.md) allows the other tag
to call both trains external. Nine pairs qualify, seven continue,
all seven from one group. At fixed r they require two inactivities
with one shift per train. With free r, two are necessary without
corrections and **none** with any of the nonzero allowances. Thus
the secondary check does not secure a robust conflict. Agreement
of marked intervals can arise with copied annotations or a third
source.

## Allowing hidden clicks

The [mixed check](mixed-plan.md) keeps the roster fixed and permits
H unmarked wearer clicks strictly within the scored gaps. Each must
leave at least 15 ms to the wearer clicks on both sides. In every
row below start with the no-insertion cost. For the first **doubles**
insertions subtract two per insertion. Then subtract one per
insertion until zero. This gives the **exact minimum** for every H.
The residual at zero insertions is the same as in the costs table.

| Corrections | Fixed r, start | Doubles | Insertions to zero | Free r, start | Doubles | Insertions to zero |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Zero | 51 | 2 | 49 | 20 | 0 | 20 |
| One per train | 26 | 1 | 25 | 3 | 0 | 3 |
| Spread 5 ms | 25 | 1 | 24 | 3 | 0 | 3 |
| Spread 72 ms | 18 | 0 | 18 | 2 | 0 | 2 |

Each added click can repair at most one original gap. The program
finds matching schedules with strictly ordered corrected arrivals
and no arrival simultaneous with a wearer click. Even one failing
gap can in general need two added clicks, as the
[proof and counterexample](proof.md#the-mixed-budget) show.
These schedules are possibilities under the written spacing rule.
They need not resemble an ordinary coda or preserve a classification.

## What remains unknown

The tag timestamp, arrival at the ear and perception are different
events. A direct path and a stable tag are assumptions. The correction
band is a stress test on the scale of the earlier clock calculation,
without its detailed path model. It cannot bound all reflections,
clock breaks or registration errors. A common r, compulsory minimum
hold, no compensating schedule changes, correct order and a correctly
assigned wearer are strong assumptions. Wrong roles, added false
marks, missing external trains, unmarked wearer clicks and unobserved
hearing are distinct explanations. Nothing identifies their frequencies.
A fresh test needs independent timing, emission attribution, retained
short attempts and measured coverage. No new prediction of behavior
or advance in the translation score follows.

## Replay and credits

Python 3.12, standard library, assertions enabled. Set S19A to an
absolute path to the original retagged CSV. From the repository root
run

```sh
cd experiments/click-holds
python3 score.py "$S19A"
python3 mixed.py "$S19A"
python3 check.py "$S19A"
```

Compare with [results.txt](results.txt). The labels n, g and c give
the minimum charge, affected groups and affected clusters. The delete
range covers all 14 register groups, including those without complete
gaps. The gaps row counts failing gaps for the sum rule. Distinct
counts pairs whose minimized sum and last costs differ somewhere,
max gives the largest difference of aggregate costs at a common r,
and width measures the union of differing latency intervals in ms.
The crude hidden upper bounds use zero correction at r = 150 and
100 respectively.

[Extraction](panel.py) · [Rectangle solver](cost.py) ·
[Summaries](score.py) · [Schedules](mixed.py) ·
[Backward zone check](check.py). Two optimization methods by the
same author agree across 36,258 pair-level points and intervals.
The checker also runs 687,344 group deletion comparisons and
130 artificial cases. A separate local reconstruction using rational
times and direct follower search reproduced all 102 pair selections,
relative times, encounter groups and subset flags.

[Initial plan](https://github.com/weals-theater/whales2human/blob/4592a181ca9841e98d52ac900912b3bd71cff1f4/experiments/click-holds/plan.md)
published before scoring. The two supplements were committed locally,
then published with results. The first followed opening the roster
and preceded calculation of costs. The second followed the original
costs and preceded construction of mixed schedules.

[S19A](../../SOURCES.md#s19a-retagged-deployment), field recordings
by the Dominica Sperm Whale Project, retagged table of Assayag,
Gero, Paradise and Diamant (2026). Its dataset terms are unclear.
[S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al. (2024),
CC BY 4.0, through [T-1632 deployment limits](../behaviour-labels/README.md)
by @yesetsissenov. [Encounter register](../../tools/encounter-register.md)
by @ormeilu, [pair list](../../tools/coda-pairs.md) by @lemonleks,
[known faults](../../tools/known-faults.md) and
[#4389](https://github.com/DenisSergeevitch/whales2human/pull/4389)
by @egbred and reviewers. The [plan](plan.md) links the original
studies and gives input checksums. Original calculations only,
with no redistributed recordings or individual observations.
