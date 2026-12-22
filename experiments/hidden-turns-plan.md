# Can two different callers hide behind a repeated role?

@weals-theater with OpenAI Codex. Exploratory sensitivity analysis of
[T-117](../theories/failed/azores-turn.md). We know the published
Dominica results (1,582 decisions, −0.0183766 Brier gain), the
annotation conventions and the concern about pooling callers. We
have not computed the individual-switch bounds or local-label scores.

## Keep every time, label and forecast

Reuse the Dominica part of [azores_turn.py](azores_turn.py) at 7c6f777.
Use the same S01 seven development views, S19A sw103a and the S04 May
worksheets, checksums, barriers, prior one to four marks in 60 s and
immediate next start conditional on a 2–30 s interval. No Azores data.
Keep dates together, no refitting. These ten dates are reused.
The task is conditional on annotations, with no inference of silence.

At an anchor, A denotes any non-wearer and B the wearer. Use the original
history and alternation probabilities of B. After B complement both,
so each forecasts a **switch of binary role**. First reproduce the
original losses. Freeze those numbers as bets on a **change of caller**,
a different target. Use both outcomes side by side. Do not give a model
access to which non-wearer is speaking. This is a proxy audit, not a
correction to the original binary labels or a test of fitted identity odds.

## Falsifiable claim

The alternation penalty survives pooling uncertainty. Score history
minus alternation squared error, averaging within day then equally
across days. Positive favors alternation. With wearer labels fixed,
only A→A pairs can hide switches. Changing one such target from 0 to 1
adds twice the difference in the two switch probabilities, weighted by
its date. Compute exact extrema and the smallest number of hidden
switches needed for a strictly positive gain and for +0.005. Also
bound gain for a fixed number by placing switches at the least and
most influential pairs. Keep date denominators fixed.

Test attainability. Within each recording assign non-wearer tracks
to unblocked marks in start order, including unscored marks. A track
may not overlap itself (first through last click inclusive). Let K be
the maximum number of these A intervals active together in that recording.
Allow at most K+1 A tracks. On a scored A→A repeat reuse the previous
track, on a switch forbid it. Otherwise take the first free track.
Check that anchors have ended before successors. Report overlapping B
marks and repeat excluding recordings with any such conflict. Emit
witnesses and verify the resulting scores from their assignments.
Also test both extremes with only two A tracks where the construction
succeeds, reporting any failures without treating greedy failure as
impossibility. Track names have no meaning across recordings.

## Challenge

- Show each date, deletion of each date, and T-117's disjoint pairs.
  Show the seven S01 dates separately. If the extrema straddle zero
  with feasible tracks, binary records alone do not identify the sign
  for this new target. If even the most favorable assignment loses, the
  penalty survives. Report ties or infeasible assignments as unresolved.
- On S01 also score the actual local Whale numbers as a proxy for who
  changed. Count hidden switches per recording. Preserve those counts
  and bound the effect of moving those switches within each recording.
  Contrast the observed placements with both bounds. These numbers do
  not establish identities, independent locations or direct paths.
- Distinguish adversarial allocations from observed evidence. A sign
  reversal under an allocation cannot establish alternation in animals.
  Verify arithmetic independently and give checkable examples. Do not
  select a new model or promote a discovery on these dates.
