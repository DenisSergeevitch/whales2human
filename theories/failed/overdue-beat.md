# T02 · Does one voice keep the beat when another click is overdue?

**Repeating B’s own last interval won.** Across seven recording dates
the mean absolute error for B’s next marked click was **17.24 ms**.
Pulling the forecast one quarter of the way toward A’s projected beat
raised it to **20.16 ms**. Doing so only after an overdue A click gave
**19.48 ms**. Retire those two timing rules. **Whether a skipped beat carries a
message remains unresolved.** There were no clear examples of the
required return to the original pace.

[PR #519](https://github.com/DenisSergeevitch/whales2human/pull/519) · @eugeneasib with OpenAI Codex · 21 December 2026 · exploratory
[initial plan](../../experiments/overdue-beat-plan.md) ·
[later challenges](../../experiments/overdue-beat-audit.md) ·
[replay](../../experiments/README.md#overdue-beat) ·
[shared rhythm](../current/shared-rhythm.md).

The original plan was committed locally before scoring. Its [first public copy](https://github.com/eugeneasib/whales2human/blob/64fe00a3733320c2ddae3aa00d7d295875cd6f32/experiments/overdue-beat-plan.md)
was uploaded after the local analysis. The audit plan followed the initial
results. All recordings here have been studied before.

## Which sound was expected?

Imagine a marked series A with two 100 ms gaps. From its latest click,
project beats at 100, 200, 300 ms and so on. If there is still no new
A mark by 125 ms, mark it overdue. A single skipped beat with recovery
could leave a gap near 200 ms followed by one near 100 ms. Ordinary
slowing before the end of a series can leave the first gap too.

We used the mean P of the last two gaps, each 30–300 ms with a ratio
of at most 1.2. Of 3,792 eligible prefixes, just **1,547** had the next
mark within 0.75–1.25 P, **377** earlier, **234** later and **1,634**
ended their row. Using the last gap alone hit 1,598. The deadline is
an analyst’s forecast. There is no evidence an animal expected every
one of these clicks.

Sixteen gaps fell within 1.75–2.25 P, against 210 in the lower adjacent
band and five in the upper. Twelve ended the row. Of the four with
follow-up, **0/4** immediately returned to the original tempo. The next
gaps were 1.43, 2.94, 2.35 and 2.26 P (S01 lines 477, 1160, 1760 and
1762). No other-role mark filled the expected window in the 16 cases.
In one case a different role clicked after the deadline and before A
resumed, lines 734 and 735. This alone cannot show a response.

**Could the screen find a hole?** Hide the next on-time mark when at
least one further mark exists. The double-gap rule recovered 761/1,264.
Of 943 deletions with enough subsequent marks to check recovery, 530
passed both tests. These deliberately chosen deletions test the method.
They do not estimate the frequency or detection rate of natural omissions.

## A decision during B’s interval

At 1.25 P after A’s anchor, keep the last other-role mark b. B must
already have an interval Q of 30–300 ms. Predict x = b + Q when it
is at least P/8 ahead of the deadline. Compare x with x + (g − x)/4
where g is the nearest beat on A’s extrapolated grid, taking the
earlier one on ties. The conditional rule uses the adjustment only
when A is overdue. We never wait for A to resume before making the
forecast. One decision per B row and click position, no substitution
if the row ends. Timing is conditional on another mark in that B row.

One view per [S01 development day](../../experiments/README.md#which-recordings-count)
gave 2,491 rows before the release screen. Remove all 59 rows ending
at or after the sw106a flag minus 30 seconds across all roles. That
leaves 2,432 rows, 13,537 clicks and 99 excerpts. Flag 45 disputed
role-1 rows using the other views only for credit checks. Of 8,678
prefixes from click three, 4,812 failed regularity and 74 had disputed
credit. From the 3,792 remaining subtract 377 early, three extra A
marks, 506 with no B yet, 761 unsuitable roles, nine disputed B rows,
43 third-row conflicts, 125 first B marks, 287 unsuitable B intervals,
1,402 expired or too close forecasts and 47 repeated targets.

There were 232 decisions. In 63/155 overdue and 15/77 timely cases
there was no next marked B click to time. The 154 scored targets came
from 130 row pairs and 33 excerpts.

For the **92 timed targets with A overdue**, B alone gave 16.16 ms
versus 18.92 ms with the adjustment, weighting each date equally.
In **79 of those 92**, the anchor was the last annotated click in A’s
row. Only 13 had a later A mark in the same row.
One of those was a double gap (477 → 478), followed by slowing.
In 67/92, B’s measured interval had already begun before A’s expected
beat. We cannot tell whether a new response has begun at the source.

Mean absolute error in ms, in order **B alone / adjust always / adjust
only if overdue**. Each day has equal weight, even the small ones.

- 2014-04-16 · 3 targets, 2 overdue · 2.15 / 7.11 / 5.18
- 2014-04-24 · 2, 2 · 7.95 / 14.24 / 14.24
- 2014-04-29 · 2, 1 · 9.49 / 9.14 / 9.13
- 2015-03-02 · 58, 40 · 41.25 / 46.53 / 45.25
- 2015-03-19 · 16, 10 · 32.13 / 32.06 / 33.38
- 2015-03-26 · 54, 31 · 18.91 / 21.47 / 21.16
- 2015-03-31 · 19, 6 · 8.80 / 10.58 / 7.98
- Equal dates · 154, 92 · **17.24 / 20.16 / 19.48**
- Pooled · **26.86 / 30.13 / 29.32**

One example with actual later marks from both voices is lines 217 and
218 at click 7 of each. B’s next mark came 36.81 ms after the deadline.
B alone predicted 34.13 ms. Adjusting pulled it back to 16.75 ms.

## Attempts to overturn the result

Both timing rules met the sample floors and missed the required 1 ms
gain over B. The conditional rule saved 0.69 ms compared with always
adjusting, also short of 1 ms. One-sided sign-flip ranks for improvement
were 125/128, 125/128 and 14/128, respectively. These seven-day
sensitivity checks do not treat clicks as independent. Omitting any
one day still cost 2.36–3.47 ms for always and 1.56–2.75 for conditional.
Removing sw061b003, the largest excerpt, cost 2.77 and 1.93 ms. Using
the release flag itself instead of a 30 s margin restored three rows
and changed no decision.

- Displacing the grid by half a beat gave 19.92 / 20.76 ms for always
  and conditional. Scaling P to 0.8 gave 19.21 / 19.79, scaling to 1.2
  gave 22.61 / 21.79. The real grid lost to two decoys for always.
- Remove pairs with any marks within 2 ms (125 left) and errors were
  15.62 / 18.52 / 18.00. Require 50 ms lead to B’s target instead
  (123 left) and errors were 17.37 / 19.12 / 18.58. Both filters
  are retrospective. At A positions 3, 4, 5, 6+ the numbers timed
  were 28, 16, 81, 29. Always adjusting lost in every group.
- Plant B exactly on the projected beat, advancing one beat if needed.
  Always adjusting saved 4.19 ms. Plant it only on overdue cases and
  otherwise use x. Conditional adjusting saved 2.49 ms over own and
  2.21 ms over always. These are artificial controls only.

**Separate descriptive replay.** The previously used [S19A](../../SOURCES.md#s19a-retagged-deployment) sw103a
recording from 2016-04-12 supplied 134 rows, 659 marks, 14 excerpts,
195 regular prefixes and zero doubles. Of 45 decisions, 33 were timed
(5 overdue, all five at A endpoints). Errors were **13.67 / 22.77 /
14.45 ms**. The shorter decoy gave 14.04 / 13.65 ms. One date is
insufficient to establish transfer.

## After seeing the results

The [second plan](../../experiments/overdue-beat-audit.md) records the
motivation. These checks cannot confirm a new prediction.

1. **Weaker alignment.** For fixed displacements h toward A’s grid,
   mean absolute error of x + w h is convex in w. On the seven dates
   its right slopes at zero were +5.03 and +6.44 ms per unit w. Even
   a common weight between zero and one quarter cannot improve either
   rule here. On sw103a both slopes were negative (−25.36 and −5.59).
   A small pull can help there despite the larger step losing.
2. **Common pace with a free phase.** Pull toward b + P instead.
   Always doing this gave 19.55 ms. Only when overdue gave 16.83 ms,
   a 0.41 ms improvement. A shorter fake period did slightly better
   at 16.73 ms. The respective 1.0 P errors on sw103a were 19.77 and
   12.67 ms. A shared pace by itself is unresolved.
3. **Look across boundaries.** Of the 12 terminal doubles, 11 next
   marks of that local role were too late and one lacked follow-up.
   Of 1,634 eligible terminal prefixes, 130 had no next same-role mark.
   Only one gap across rows (line 176) was near double, followed by
   1.71 P. On sw103a, 37/45 had follow-up and none was a double.
4. **Continuation.** B continued in 92/155 overdue versus 62/77 timely
   decisions. This raw difference can reflect position in a coda.
   Leave one date out, train on the others. The history model uses B
   role 1 versus other, B position, gap and elapsed time, A position,
   period, elapsed time and (newer−older gap)/P, time since b divided
   by Q and recent activity. Adding overdue increased equal-day Brier
   loss from 0.02699 to 0.02740. It lost on six days, improved only
   on March 26 and gave 0.13811 vs 0.13877 on sw103a (history first).
   After omitting each day and refitting, gains ranged from −0.00068
   to +0.00025. Only omitting March 2 reversed the sign. The first
   implementation passed a set to NumPy membership and produced empty
   training folds. We discarded that run, passed an ordered list and
   added split checks. A separate implementation verified the scores.
5. **Added at review.** In 18/154 cases the closest beat to x had
   already passed, though the forecast remained in the future or at
   the deadline. Restricting g to cases where it had yet to pass
   gave 17.41 / 19.38 / 18.53 ms (136 targets). On sw103a this gave
   12.85 / 17.75 / 12.51 (25 targets, four overdue).

## Evidence limits and credit

These are local roles with no independent localization. A shared label
can pool callers. Proximity checks cannot identify echoes or account
for travel time to a listener. The annotation may miss an actual
click or split a series. Neither movement nor the shared environment
is independently measured here. No claim of silence, hearing, deliberate
omission or meaning follows. The narrow timing forecast fails. The
ten-case, three-date floor for a skip with recovery was never reached.

A next test needs new continuous recordings, two independently localized
sources, blinded checks of each alleged hole and matched ordinary
endings. Measure deviations after the earliest possible arrival against
each animal’s own rhythm and movement, including ongoing responses.

Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas, Project CETI
and the Dominica Sperm Whale Project supplied
[S01](../../SOURCES.md#s01-dominica-dialogues). Assayag, Gero, Paradise
and Diamant supplied the [S19A retagging](../../SOURCES.md#s19a-retagged-deployment)
of DSWP material. Use the ledger for pinned versions and terms.
The authors’ original studies did not report this analysis.
[W03](../../discoveries/paired-starts.md) tests a different timing bound.
This work concerns an ongoing interval, unlike
[#36](https://github.com/DenisSergeevitch/whales2human/pull/36),
[#105](https://github.com/DenisSergeevitch/whales2human/pull/105) and
[#482](https://github.com/DenisSergeevitch/whales2human/pull/482).
Compare a present click in [#231](https://github.com/DenisSergeevitch/whales2human/pull/231)
and [#242](https://github.com/DenisSergeevitch/whales2human/pull/242).
Codex designed the rules, wrote the implementations and checked every
decision and timing error using a separate integer-time replay.
