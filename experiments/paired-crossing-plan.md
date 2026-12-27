# Does a stretched final gap predict a vertical reversal?

25 December 2026 · @loglapa with Codex · exploratory forecast audit

[The magnitude test](https://github.com/DenisSergeevitch/whales2human/pull/2932)
ignored direction and [T-2091](../theories/failed/paired-reversal.md)
measured acceleration alternation. Here a slowing finish could mark
a transition between activities. Test whether the listener changes
vertical direction in the next five seconds. Ordinary reversals near
a pause or during already unstable motion are the main rivals.
See the [listener guide](../theories/current/listener-summary.md).

Reuse [T-2670](paired-context-plan.md) and paired_context.py for
the seven pinned files, repaired pressure masks, links and ticks.
All three 2015 Dominica dates have known movement outcomes, including
overlap across S01 and S19A. Group all views by date. No training,
reservation or holdout. Before new scoring we counted only annotations.
Final gap longer than first marked just 5 of 123 links, none on
March 19. Final longer than penultimate marked 44 on all three dates
combined. Use the latter local tempo change. No other cues screened
in this cycle. Require both tags to agree on the strict comparison.
Equal gaps count as false. A has wearer credit, B a nonfocal mark.
Retrospective linkage cannot verify caller identity, direct arrival,
echoes, clock order, hearing or sensor delay.

## What could this study detect?

Three favorable date signs give at best 1/8 one-sided, or 1/4
omitting a date. With a fixed ten percentage point increase, Brier
gain on flagged calls is positive exactly when observed frequency
exceeds mean baseline there by more than five points. This audit can
resolve that forecast ranking on known calls only. It cannot rule
out a biological response or pass a translation check.

## Frozen forecasts

Issue at t = floor(10 × (B end + 1 s)). Displacement is last minus
first one-second median depth over 50 ticks, positive down. Use B
windows ending at t−100, t−50, t and t+50, denoted w, b, c and y.
Predict 1 if c*y < 0 else 0. Exclude incomplete windows or c=0 or
b=0 (needed for earlier control). Keep zero targets as nonreversals.
A sign change in net movement need not be a sustained turn.

Set baseline probability to .40 if abs(c) < .50 m or b*c < 0,
else .10. These are round stress-test values, not fitted rates.
Add .10 only for a stretched finish. Compare baseline, always
adding, adding only otherwise, and adding on the previous eligible
flag cyclically within B tag ordered by B start then line (singleton
unchanged, retrospective diagnostic). Earlier control replaces
(b,c,y) by (w,b,c) using the original flag. This includes the call
in its target and tests motion already underway. Freeze all forecasts
before scoring. Verify truncated histories. Report later B starts
in (t,t+50] only after prediction.

Use squared probability error. Average equally by call within date
then by date. Print individual lines, times, flags, histories,
predictions, outcomes and losses. Report losses to exclusions, counts
and events by flag and baseline risk, wins/ties/losses versus baseline,
each date, each omitted date, pooled errors and descriptive one-sided
date sign flips for gain (baseline minus cue error). Rerun separately
with means, t ±5 ticks, tighter .10 s link tolerance, .05 instead of
.10 increment, and requiring abs(y) ≥.10 m for a reversal (apply to
earlier target too). Report membership changes and gains.

Require both flags on all three dates and ≥20 calls per class overall
else insufficient. Retire if gain ≤0 or either constant schedule
(always or opposite flag) does as well. Candidate only if gain ≥5%
of baseline error, exceeds earlier gain, beats rotation and is positive
each date and rerun. Otherwise inconclusive. No tuning. Independent
arithmetic check. Confirm only on unused paired dives with continuous
sound and synchronized depth, verified caller identity and arrivals.
Replay with python3 -I experiments/paired_crossing.py "$D".
