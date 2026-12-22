# T-642 decision log

[Plan](expected-turn-plan.md) at 5bb27efb · [scorer](expected_turn.py)
at 0d6f0daf · [PR #642](https://github.com/DenisSergeevitch/whales2human/pull/642)

## After development, before later dates

The independent implementation finished its development run first. Its
author had the plan and indexing conventions but no primary source code.
It used quaternions and a separate regression calculation. Its totals
arrived while I was finishing the reporting and rotation code. The first
primary run agreed on all 780 slot keys, outcomes and forecasts to 1e−9.
I also checked synthetic constant rotation, decision indices, band edges,
ambiguous entries and a competitor just after the decision.

- S19A + S06, 430 marked / 780. Date-mean squared error .193875429
  to .190232585 (1.879% saving), repeat .306630535. Coefficient −.089965
  per mark. One of 999 rotations did as well. Earlier outcome .223717043
  to .223992205. Omitting 061b saved 1.820% but omitting 106a left
  only 0.341%. No threshold or primary model changes.
- The independent recount flagged an asymmetry at excerpt edges. On 42
  of 350 unmarked slots but only 17 of 430 marked ones there was no later
  start in the REC after decision. Movement can be observed after the
  annotations run out. Some annotations also enter several forecasts.

### Extra challenges chosen now

These are post hoc on development. Run the same checks on the later panel.
Do not promote a subset or a different model to the primary verdict.

1. Re-score fixed predictions where any role starts later in the REC
   within 10 s of decision. Separately require another start by the same
   role in that interval. Both filters use the future. They probe loss of
   annotation and ending a run and cannot be deployed or certify coverage.
2. Keep the earliest decisions with no reused anchor or return line,
   without refitting. Also check excluding slots with any anchor or
   return flagged as pulse-near the wearer, and drop the smallest date's
   single most influential slot. Pulse labels use the first three clicks
   retrospectively as in [T-336](three-click-pitch-plan.md).
3. Refit with richer context in both forecasts. Add counts of wearer
   and other non-target starts in the band, prior starts of the target
   role in that REC within 20 s before the band, time since the first
   mark in that REC capped at 60 s, and the previous same-role interval
   before u (capped at 20 s, use 20 when missing) and its absolute
   difference from v − u. This lets ordinary bout progression and
   concurrent activity explain both continued calling and slower turns.
4. Check the known-at-decision constraint more strictly. Require at least
   three clicks already marked for every positive return (drop the
   uncertain cases, never turn them into zeros). Report losses without
   refitting. A label could still depend on later annotation.

## After those development checks

The gain remained positive for bracketed slots (.001962), same-role
continuations (.001918), disjoint lines (.004750), excluding pulse-near
roles (.004155), returns with three clicks by decision (.001465), omitting
line 3259 as second anchor (.002864), and richer context (.003436).
The primary CSV was byte-identical. An independent skeptical review found
a stronger objection. On **every** development date, B was rotating more
on average on marked slots during the two seconds ending at decision.
That interval overlaps the mark. On three dates B was still rotating
more on marked slots during the target window. A fall relative to a
high recent level can look like a response even if it is predictable.

Before opening the later panel, add two diagnostics on these same slots.
First, move the outcome and sensor history back 4.6 s (outcome ends at
the left edge of the band, history through t − 4, past onsets before
t − 5.2). Like the earlier placebo this conditions on the anchor gap.
Second, augment the richer models with the eight successive half-second
log rotation rates ending at decision to capture finer motion. Report
marked minus unmarked mean log rates by date and screen the circular
null by additionally preserving role within REC. These are exploratory
challenges, not new success criteria.

## Freeze for the later panel

With half-second history the development gain is .002040 (1.072%).
For the immediately preceding movement the gain is .000018 (0.010%).
One of 999 within-role rotations matched or beat the primary gain.
All 14 development coverage exclusions lacked history through decision
under the buffers. None failed only for follow-up. The primary CSV is
still byte-identical. Freeze this code and the original decision rule.
Treat 097a, 100b and 103a as already used in other work even before this
comparison. There is no prospective replication panel.

## Later result at 59670724

67 marks / 126 slots. Repeating the latest rate scored .203086089,
history .150237919 and adding the mark .150059241. The 0.119% saving
passes the planned positive-gain check. All three dates have both classes.
The earlier outcome worsened by .000085. The closer pre-band outcome
improved by .001108, more than the primary saving. The direction reverses
without 103a, on disjoint lines, after a 20 ms screen, excluding pulse-near
lines, or given richer bout context. No thresholds changed.

Post hoc decomposition of the CSV exposed a problem. In the 67 marked
returns, adding the cue lost on **every** later date. There were 30 wins.
Unmarked opportunities contributed all the net gain. Excluding one slot
at a time reversed the later gain in 25 cases. These are diagnostics of the
two frozen predictions, not evidence that a call never matters.

One last check on these spent data. Report that decomposition from the
scorer and distinguish changing the fitted history from changing just
the cue. Replace the cue at prediction by the training proportion in the
same fitted model. Also end movement history at the left edge of the
band instead of the decision, keeping both models' targets, slots and
acoustic histories fixed. Higher rotation through decision on marked
slots on all ten dates might have created a forecast correction specific
to that history. No new test sample remains.

Keeping the augmented model's movement coefficients fixed and replacing
the mark by its training frequency also beat using the actual mark on
marked slots on every later date. Ending movement history at the band
opening reduced development savings to 0.145% and reversed later savings
to −1.419%. Neither calculation replaces the original.

A post hoc source audit first tried exact REC and TsTo against S01.
That left 480 development lines and 130 later lines unmatched. Allowing
1 ms did not fix the REC mismatch. With tag and exact TsTo instead, all
1,156 development lines and 120 later lines had a unique hit with the
same role. The other 66 are on 103a outside S01. The truncated sw061b00
in S19A spans three S01 labels. No scored slot straddles those labels.
As a check, split development rotations by S01 recording as well as S19A
REC. This checks the null, not a new prediction.

The joint recording check moved labels in 50 mixed blocks. Zero of
999 rotations matched the development score (add-one tail .001).
The independent later recount agreed on all 126 keys and forecasts.
[The checker](expected_turn_check.py) packages the independent selection,
quaternion and augmented least-squares calculations with a new CSV
comparison. It verifies both original panels, not the sensitivity runs.
