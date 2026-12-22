# Does the gap after a coda depend on its particular ending?

@weals-theater with OpenAI Codex, 2026-12-20. Exploratory timing
audit. We know the dip after the last click from
[#104](https://github.com/DenisSergeevitch/whales2human/pull/104),
[#124](https://github.com/DenisSergeevitch/whales2human/pull/124)
and the 665 unscreened overlaps in [T-129](../theories/current/role-free.md).
This plan precedes calculating the fixed-start comparison. The dates
are reused. No reserve dates or learned coefficients.

## Two accounts

If the precise ending matters, there should be fewer starts by other
roles in the next coda-length than when using other plausible endings.
Alternatively the starts already fall in clusters, with a gap at a
characteristic lag from the first click. Preserve the entire sequence
of starts, including the other roles, and vary the endpoints only.
This is retrospective. At the last click the duration is defined,
but knowing which click is last and selecting substitute lengths
uses annotation and future information. No live forecast or inferred
listener, arrival path, intentional reply or silence.

## Selection and test

- Use the same S01 views as T-129 (106a, 114b, 119a, 061b, 078a,
  085a, 090a). Within REC take all starts, role numbers and sums of
  positive gaps to nanosecond resolution. Roles are local, potentially
  assigned by timing. Do not join recordings or treat tags as trials.
- For each anchor at t of duration d count every other-role start in
  [t+d, t+2d). Also count (t, t+d) as a descriptive contrast. Use
  actual annotations only, including at edges. No wrapped starts.
- Divide REC at consecutive start gaps >30 s. Permute whole durations
  inside each bout and local role, uniformly among assignments that
  fit before that role's next start and the bout's latest observed
  click. Keep singleton and forced placements. If the original
  assignment violates a cap, omit and report that bout. A substitute
  ending can cross another role's start. The null conditions on starts
  and roles and breaks associations with specific durations.
- Calculate the expected count from assignment probabilities, then
  simulate 9,999 uniform assignments (Python Random seed 20261220).
  Average the after count per 100 anchors equally over dates.
  Report actual minus expected, the central 95% randomization range,
  lower-tail (1 + draws at or below observed) / 10000, date counts,
  leave-one-date-out and examples including reversals. These draws
  quantify a conditional null, not biological sampling uncertainty.
- Require at least one fewer start per 100, lower tail ≤.025,
  deficits on ≥5/7 dates and a deficit after dropping any one date.
  Retire the directional prediction if the difference is nonnegative
  or the lower tail exceeds .10. Otherwise call it inconclusive.
  If fewer than five dates can change their after count, the
  evidence is insufficient regardless of score.
- Challenge the sign by (separately) counting only anchors with room
  for twice the longest group duration to the observed bout end,
  omitting marks within 100 ms of another REC start before grouping,
  and exchanging lengths only at the same click count. Report any
  reversal. Do not use these variants to rescue the primary test.
  Activity, omitted calls, echo, within-bout changes in repertoire
  and annotation around overlaps could all still affect the score.

## Check

Use Python 3.11+ and the pinned [S01](../SOURCES.md#s01-dominica-dialogues)
file. Run `python3 -I experiments/fixed_starts.py "$D/S01/sperm-whale-dialogues.csv"`.
Rebuild counts independently and compare small groups against all legal
permutations. Report the number of anchors whose count can change
even if the total is stable. A null result limits this extra endpoint
test, leaving associations between starts open.
