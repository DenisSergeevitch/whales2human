# If A's pursuits come closer together, does B's next one come sooner?

2 January 2027 · T-4291 · @weals-theater with OpenAI Codex ·
Exploratory [listener question](../../theories/current/listener-summary.md).

[T-4291](../../theories/current/buzz-wait.md) compared B's restricted
wait after A's buzz with other moments. Its [opportunity audit](../../theories/failed/buzz-opportunity.md)
found controls where a start could not occur. Here every issue
follows a positive A buzz mark and looks forward. Only the order of
the two most recent onset intervals is withheld from the joint
forecast. If A is finding prey at an increasing rate, B may pursue
sooner. The rival explanation is an already productive hunting patch
plus B's search history. [#3941](../../theories/failed/paired-feeding-order-strokes.md)
tested B's strokes and [#4001](../../theories/current/pursuit-search-recovery.md)
A's own return. I have seen these reports and used this archive for
turns, overlapping buzz endings and clock checks. This is a new
forecast on reused marks, without new whales or confirmation.

## Cases

Use [#3107's S2648R extract](../dc-blackfish-audit/extract/README.md)
`s2648r_audit_rc_buzz.csv.gz`, SHA-256
`68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d`.
Keep [#3404](../paired-effort-plan.md) directions plus close pair
241. Hold out each whole group for scoring, including overnight time,
other tags, and overlapping S101B, S148M, S299R, S160W and S429C
records. Use no other tables and all sessions.

| Starts | A → B |
| --- | --- |
| 18 July 2005 | sw05_199a → b, b → c, c → a |
| 1 and 5 July 2017 | sw17_182a/b and sw17_186a/b separately both ways |
| 29 August, 1, 12 and 16 September 2019 | sw19_241a/b, 244a/245a, 255b/c and 259a/b separately both ways |

Use GMTtime and duration, Python float times 1,000 then round ties
to even separately, add as milliseconds. Remove invalid or
nonpositive durations. Within each tag and label, merge touching
or overlapping spans. Intervals [start,end). RC means regular
clicks and BUZZ a rapid pursuit mark. List membership does not
establish whose sound it was.

- For each A BUZZ onset s set t=s+3 s, requiring that A mark through
  just before t (end ≥ t). Require the previous three consecutive
  BUZZ onsets and all three onset gaps g1, g2, g3 in time order to
  be in [5,180] s. Require g2 ≠ g3. Compression means g3 < g2.
- Require one B RC spanning [t−5 s,t), no B BUZZ overlap with
  [t−10 s,t), three past B BUZZ starts before t and the last
  within 300 s. Require the earliest RC or BUZZ on each list by
  t−300 s. Veto any pairing of the four A starts with a B buzz
  start before t within 1 s. Keep all qualifying decisions,
  overlapping targets included. Only earlier marks can qualify a
  decision. End at t counts as still open immediately before issue.
- For follow-up require any B mark ending at or beyond t+30 s.
  Score the wait in seconds from t to the first B BUZZ start at
  or after t, capped at 30, including 30 if none. Only listed onsets
  are tested. This screen is for administrative censoring. A later
  mark does not prove continuous auditing.

## Forecast and decision

Difference between rows is the sum of absolute differences of
the following features in seconds, logarithms base 2.

- B alone. Log of RC age, log time since last B BUZZ start,
  logs of each of the latest two B onset gaps, number of B BUZZ
  starts in [t−300,t) and B RC seconds in that window divided by 60.
- Joint. B plus log g1, log min(g2,g3), log max(g2,g3), A RC
  seconds in [t−300,t) divided by 60. The last two intervals
  can be exchanged without changing their two summary values.
  Other features can still carry information about order.

Predict mean wait over the 25 nearest scored decisions in other
groups. Break ties by group order above then B code then t.
Require at least 25 training decisions. Add the following updates
to the joint prediction separately and clip to [0,30].

- Subtract 2 seconds times (compression indicator − fraction with
  compression among joint neighbours). Predict a shorter wait
  for the same ordered alternatives when the later gap is shorter.
- Mirror by adding that term instead. Also use an older indication
  g2 < g1 in place of compression in both case and neighbour
  fraction, subtracting as above.

Score squared error, mean within group then equal groups. Compare
to B alone, joint, mirror and older indication. Require at least
four groups with ≥5 scored of each compression status. Use all
scored groups in the mean. Insufficient support leaves unresolved.
Otherwise retire this update unless it saves ≥1% against joint,
beats every alternative overall and beats joint in ≥4 groups.

Show each group's waits, errors, UTC dates and an opposing example.
Refit leaving each group out. Rebuild with A's marks shifted by ±5
and ±15 s within each directed comparison. Also refit keeping just
the first eligible decision per B RC before checking follow-up.
Require positive gain over joint under each deletion and timing
or repeat check to retain a lead. Otherwise unresolved. Abstain on
a sensitivity with fewer than three scoring groups. Check the primary
assignment and scores independently. Days and repeated marks share
conditions, fits share training. No absence or hearing inference.
Only 241 has strong evidence for sustained proximity. The next test
would need measured arrivals, depth, prey and close pairs on new dates.
