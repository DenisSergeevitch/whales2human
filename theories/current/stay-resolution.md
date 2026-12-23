# When can a perfect forecast still fail a test of a long stay?

[T-1003](https://github.com/DenisSergeevitch/whales2human/pull/1003)
· @weals-theater with OpenAI Codex · 21 December 2026
· [Plan](../../experiments/stay-resolution/plan.md)
· [Proof, input versions and reproduction](../../experiments/stay-resolution/)

**Ten or eleven cases can never pass the full #325 recipient rule.**
Twelve can, in favorable layouts. Surviving any one wrong answer
from perfect takes at least 14. These arithmetic minima assume valid
conditional exchange. They are not recommendations for field effort.

## The observed comparison

[@Takexito in #325](https://github.com/DenisSergeevitch/whales2human/pull/325)
used the first eligible opening of an excursion by a tagged caller A.
At click five, both whales must be deeper than 10 m. If A's first
four gaps sum to less than 0.5 s, predict no sustained shallow visit
by B starting in the next 20 minutes. A visit requires five seconds
at or above the 10 m boundary (depth ≤10 m). Follow-up requires
1,205 seconds. Prior descent predicts the same stay when B's speed
downward is at least 0.9 m/s from six to one second before A starts.

The published recipient sample retains 12 of 38 candidates. It loses
15 without clock links, seven shallow recipients, three without
coverage and one duplicate after caller screening. Sound is right
12/12 versus 10/12 for B speed, one-sided p=.25. Both wins occur
while A is already descending. [@vezmenov in #332](https://github.com/DenisSergeevitch/whales2human/pull/332)
already found 12/12 for A **or** B descending and for a B speed
or depth alternative. A depth cut chosen after inspection can
separate these cases too. Shared dive state is a live explanation.

The rule requires at least ten cases over at least two dates.
Exchange fast labels within recipient deployment × B prior descent.
Require p≤.05 and strictly more correct than B speed, both overall
and after dropping the largest date (earliest tie). The sample
minimum is applied before deletion. On the four dates in order
the counts (fast/total) are 0/1, 1/1, 4/7 and 3/3. Removing
31 March 2015 leaves only one placement and p=1, as reported.
Even changing the fast counts and merging all cells within each
remaining date could give only three placements. The old **date
sizes alone** preclude success, regardless of the response labels.

## Sharp limits for new cases

With n cases and f fast in a cell, there are C(n,f) placements.
Multiply these counts over cells to give M. A perfect score has
p=1/M. Any score has p at least that large. One error from perfect
can leave as many as T tied placements where T is the largest
of n−f+1 for a fast flip or f+1 for a slow flip across eligible
cells. To survive every single outcome reversal, require M≥20T
and at least three disagreements between sound and B movement in
**each** panel. Flags, eligibility, movement and clocks stay fixed.

Over every split into deployment and prior-state cells, the best
possible M after deletion at ten or eleven cases is 16 or 18.
At twelve and thirteen the best M/T is only 16. At fourteen just two
date-size layouts accommodate every single error. Give each date a
fresh deployment, one prior state below the descent threshold and
half fast (round up). The following examples survive **any** deletion.

| Dates | Minimum with perfect answers | Minimum with ≤1 wrong |
| ---: | --- | --- |
| 2 | 12 as 6+6 | 18 as 9+9 |
| 3 | 12 as 5+5+2 | 15 as 5+5+5 |
| 4 | 12 as 4+4+2+2 | 14 as 4+4+4+2 |
| 5 | 12 as 3+3+2+2+2 | 15 as 4+4+4+2+1 |
| 6 | 12 as six pairs | 15 as 3+3+3+2+2+2 |
| 7 | 13 as six pairs and one singleton | 14 as seven pairs |

[Bounds](../../experiments/stay-resolution/bounds.csv) ·
[Witnesses](../../experiments/stay-resolution/frontier.csv) ·
[Count check before scoring](../../experiments/stay-resolution/screen.py).

**Adding cases can undo a pass.** Give the first date six slow
openings, the second three fast and three slow. With perfect answers
and neither date descending at baseline, dropping the first leaves
p=.05 and three wins. Add one fast case to the second and it becomes
the date dropped. The remaining six now give p=1 and no win.

**More dates can also fail.** At one case per deployment, or when
each cell has only one opening type, M=1 at any size. Suppose
instead 24 cases have independent fair flags and one non-descending
cell per date. The chance of arithmetic feasibility with perfect
answers is 0% for 24×1, 72.56% for 12×2, 99.40% for 6×4 and 99.37%
for 2×12. At 20% fast these become 0%, 25.63%, 77.24% and 72.51%.
[These probabilities](../../experiments/stay-resolution/chances.csv)
use no outcomes and give no assurance of predictive power.

## When order matters

Exchange may break runs of similar openings and shared stays. Two
post-plan stress tests use artificial sequences, with fresh tags,
one non-descending cell per date and half positive in each series.
All probabilities below require passing both tests on the same panel.

1. [Uniform circular phases](../../experiments/stay-resolution/phase.md).
   Give each date one contiguous fast run and one stay run with
   independent phases. The full exchange falsely passes in 17/144
   (11.81%) at 2×12, versus 103/8712 (1.18%) when uniformly scattered.
   At 4×6 the figures are 6.94% and 2.02%. Shifting whole runs
   instead gives 0% at 2×12 even with **perfect** alignment,
   since only twelve shifts survive deletion. [Exact results](../../experiments/stay-resolution/phase.csv).
2. [Finite sequences without wrapping](../../experiments/stay-resolution/linear.md).
   Generate both sequences independently with probability .90 of
   repeating the previous bit before conditioning on balanced margins.
   At 2×12 full exchange passes 13.31% under this null. At .75 it
   passes 3.76%. Making only cues persistent (.90 vs .50) restores
   1.18%. Preserving the cue transition count as well as the margin
   gives 0.037% at .90/.90 but passes only 20.22% even with copied
   outcomes. At 6×4 it gives 0.62% under that null and 100% with
   copying. [All controls](../../experiments/stay-resolution/linear.csv).

These are specific constructed laws. Neither is fitted to real tags.
No exchange, circular or otherwise, is justified by counts alone.

## Next test

Use a separate passive panel. Before looking at answers, check
clock coverage, visibility of both opening types within cells,
pressure calibration and repeated views of the same excursion.
Keep all eligible cases. Log shared recipient excursions, overlapping
windows, social groups and bouts to define defensible exchange units.
Precommit to movement rivals including both speeds and prior depth.
Do not tune the shuffle to pass. A predictive win would still need
evidence of an audible arrival and controls for common context before
any interpretation as a response. No new pressure samples were read.
