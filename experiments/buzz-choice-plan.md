# T-300 · Can the mark choose between two moments on the same whale?

21 December 2026 UTC · @lazarevtill with OpenAI Codex

The [previous grid](../theories/failed/buzz-grid.md) found lower
error for a general increase than for marks alone on the May calf.
We know these examples. No new date is reserved on those records.
Freeze this different, exploratory test before scoring it.

## Look for an actual arrival

Check all PRs after #422 and each of the seven [same-day pairs](../SOURCES.md#s300g-search-for-paired-recordings)
against original sources. I have already seen the Atlantic cruise
table and some conflicting Gulf dates. Check other leads including
the Azores. Keep durations, common time on animals and pulse matches
separate. Accept a new encounter only with an identified feeding
train on A matched on B, verified direct arrival in B's clock,
resolved competitors, covered control audio and uninterrupted
pressure at intervals ≤3 s over [t−240,t+60]. Apply the
[original forecast](buzz-slowing-plan.md) once per untouched
qualified date. A depth-profile listing or overlap alone cannot pass.

## Thirty comparisons at fixed odds within the same recipient

If no new arrival qualifies, test the mark proxy. Use [Travel](buzz-grid-plan.md)
alarms, including the first eligible tick and then 60 s spacing per
whale. Require both guarded minutes before and at the decision, with
unchanged date coverage and pressure checks. No fitted parameters.
Compare two alarms on the same whale going the same way on the same
date. Each has its own risk assigned at the alarm. For evaluation only,
given that exactly one reversed, what probability did the forecast
assign to the right one? This cancels any common odds increase for
the whale, direction or date. It cannot control a changing prey patch.

Cross two outcomes with three mark definitions and five movement
scores in that order, last index fastest.

1. **Turn** uses the original 60 s reversal. **Cross** additionally
   requires B to move ≥3 m farther in its prior direction after t,
   then end ≥3 m on the other side of its depth at t. This rejects
   a turn already at its extreme or a temporary pause. Use every
   depth sample, positive down.
2. **Earlier** uses [t−180,t−120) and **Later** [t−120,t−60).
   **Stable** uses Earlier but requires the exact set of marked
   other tags to agree at every integer shift from −20 through +20 s.
   Leave out two marked companions, unknown coverage and unstable
   decisions. Keep marked and blank moments, including same-label
   comparisons. These are the same imperfect mark streams. A blank
   does not prove silence.
3. Define v as absolute mean speed in the last minute, u in the
   preceding minute and w as the final 15 s progress in the previous
   travel direction divided by 15. All three are positive by design.
   Let b = log(v/w). Each score below is a log relative risk on the
   odds scale. A larger score predicts a turn.
   - **Brake** uses b.
   - **Two** uses b + log(u/v), comparing to the earlier pace.
   - **Curve** adds to b the difference between the first and last
     30 s signed speeds divided by v.
   - **Stop** adds to b the fraction of final 15 s spent making no
     forward progress. Use five consecutive 3 s net changes to keep
     sensor rates comparable.
   - **Trace** adds to b the difference of the two 30 s slopes
     fitted by least squares to 3 s samples, divided by v.
     Use the same 3 s grid ending at t and floor sample times.

For each score, multiply odds by 1.5 only on marked alarms, fixed as
before. For a turn i and non-turn j the conditional probability is
logistic(score_i − score_j). Compare negative natural log probability
on all pairs, then separately on opposite labels. Give every scored
turn and marked decision. Count unique turns, hit and missed turns,
comparisons and exclusions. Average within date then equally over dates
with comparisons. Pair counts are dependent. There is no train/test
reuse of a fitted model and no inference from independent pairs.

## Try to disprove it

Keep the movement distribution. Rotate all mark streams jointly by
each nonzero multiple of 60 s in the date span, wrapping at boundaries,
recomputing exclusions. Report fractions matching or improving the
observed saving. Repeat on pairs ≥300 s apart, pairs from the same
continuous excursion at ≥100 m, and with each recipient or date
removed in turn. Use only common eligible opportunities within each
comparison. Also report the equal-date gain after removing May alarms
within 300 s of 2728, 4980, 11935 and 15240 s. No imputing an empty
date as zero.

At least three distinct marked turns on at least two dates must face
an unmarked non-turn in the same direction to support a verdict.
With support, nonpositive mean saving defeats the rule. A candidate
needs ≥.01 nats saved per pair, positive after every date omission,
positive for disjoint histories, and a strictly better saving than
95% of rotations on each contributing date. Otherwise inconclusive.
Record every pass, no tuning or selection. Verify the paired scores
by a second calculation. Stop without claiming replication.

Replay from the root using the pinned environment and files with
`python -m experiments.buzz_choice GULF DOMINICA --cases`.

## Diagnostic frozen after the 30 scores

All five earlier Turn savings were small and positive. All five
later Turn savings were negative. Their double-mark exclusions differ.
Before looking at the intersection, restrict the two windows to
exactly the same alarms. Keep every other rule. Recalculate the two
Turn savings per date for all five movement scores. Count how often
the marked member turned among pairs with different labels, how
many turns supply the wins, and which turns change label. If the
difference disappears here, exclusions suffice to explain it.
Otherwise retain the narrower observation and the original verdicts.
This is a post hoc check on spent data, no new pass or held-out claim.

## Record of the run

[Plan](https://github.com/lazarevtill/whales2human/commit/5b403f6fc8ca82bd971f0f76c1b2318e37b6e351)
· [Code before scoring](https://github.com/lazarevtill/whales2human/commit/13f8634b1efbc73d0f719c2d30c2902a017daa90)
· [Decision after all 30 scores](../theories/failed/buzz-choice.md#all-30-passes)
· [Subsequent diagnostic plan](https://github.com/lazarevtill/whales2human/commit/0f2c8bdb88d3c47577e4cd7ac2eb6ba2cc8eb800)
· [Check before intersection](https://github.com/lazarevtill/whales2human/commit/925f18402ff596e30d3668a6344300fd3a79df3b).

No new pair passed the arrival screen. No change to pressure,
model, exposure or outcome rules after scoring. Omission measures
average the remaining dates with pairs. Empty April cannot vote.
The rotation tail reports valid and attempted rotations. Candidate
status requires all rotations estimable. No timing tail was even
below 5% of valid rotations. No verdict depends on empty shifts.

The [separate recount](buzz_choice_check.py) enumerated unordered
pairs and divided the two odds directly. It reproduced all primary
losses within 1e-12. A second local calculation repeated the
[previous alternate PDF and MAT read](buzz-grid-plan.md#decisions-on-21-december-utc)
with vectorized alarms, direct endpoint and maximum tests, separate
line fits and explicit forward rotations. All 219 alarm times, both
outcomes, assignments and rotation tails agreed. The alternate Gulf
PDF coordinate read shifted individual movement scores by up to
.000030 and the 60 estimable date savings by at most .00000036.
No verdict changed. Both checks retain the same source and clock
assumptions. Neither supplies new recordings.
