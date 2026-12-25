# Do two instruments on the same whale agree on a return to the surface?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory, before event scores

[The one-forecast-per-ascent study](https://github.com/DenisSergeevitch/whales2human/pull/553)
uses the first reading at depth ≤10 m after reaching ≥100 m and counts
the next 15 minute starts in the upper 10 m. Would changing the tag
change the event or its outcome? If the two records measure the same
single upward crossing on correctly dated grids, their crossing
intervals must overlap. If they then follow one uninterrupted shallow
bout, their exit intervals must also overlap. A single clear interior
contradiction is enough to reject strict interchangeability.

## Already known

Use [Wensveen et al., S160W](../SOURCES.md#s160w-norway-2019-paired-tags)
minute starts and depth_first only. [Field records](../SOURCES.md#s164f-double-deployments)
identify 248a/b and 250a/b as two devices on one animal per experiment.
No between-whale hypothesis, caller assignment or hearing claim.
[The earlier audit](../theories/failed/two-tags.md) compared buzz
labels and reported median nearest depth gaps of about 3.3 and 18 m
on its analysis rows. We know the masks, clocks, coverage and results
on other whales. We have not compared these ascents or their outcomes.

Both study masks exclude 248a and 250b entirely. Deliberately use all
phases for this instrument check. No reuse as independent animals or
baseline behavior. The 248 grids align. On 250 the closest B start
is 24.8 s before A, the next one 35.2 s later. No fitting, shifting
the clocks to improve a match or selecting an accurate device.
Shared processing, tag position, depth offset, clock error, rapid
recrossing and minute sampling can affect agreement.

## Detection and matching

1. Work separately per deployment, a then b. Use UTC in integer
   tenths of a second. Keep the closed intersection of the two
   time spans [L,U]. Check unique 60 s steps, finite depths and
   source row names. Fail closed on an input gap. Start unarmed at L.
   Independently arm on depth ≥100 m, emit the first depth ≤10 m
   and reset, even if this event will be excluded.
2. Retain every event for matching. An interior event must start
   in [L+180 s,U−1080 s]. This leaves a 180 s search margin at
   both ends as well as 15 minutes of follow-up. Take reciprocal
   unique nearest starts ≤180 s apart and keep a pair when at least
   one event is interior. No pairing by depth similarity or outcome.
   Report both directions, all unmatched interior events, ties and
   edge exclusions. Require at least three retained pairs per
   deployment for a positive statement. Ambiguous ties are unresolved.
3. For each event at t the upward crossing lies in (t−60 s,t].
   Require a nonempty intersection, equivalently |b−a| <60 s.
   Give signed differences, exact same timestamp counts, both
   directional denominators and source locators. Test all interior
   starts against any opposite event under this strict limit too.
   As controls, move the opposite event list by −60, +60, −300 and
   +300 s without wrapping and repeat that last check on the same
   interior starts. Do not move depths or refit.
4. Count the next 15 depth starts ≤10 m on each tag's own grid.
   Report exact agreement, absolute differences, agreement within
   one reading and maximum error. One common bout permits zero
   difference on 248 and at most one on 250. Test the stronger
   exit constraint where neither series returns after leaving.
   With c consecutive shallow observations after t, the downward
   crossing is in (t+60c,t+60(c+1)] in seconds, or (t+900,∞)
   for c=15. Require intersecting intervals. Report censored and
   reentry cases separately. Never impute an exit after follow-up.

## Decision and challenges

One interior start with no compatible opposite bracket rejects
identical onset detection. One unambiguous pair with compatible
onsets, no reentry and incompatible exits rejects the single-bout
interpretation of the endpoint on that pair. Do not use an onset
failure again as evidence against the exit alone. Otherwise report
compatibility on tested events only. Insufficient support or ties
without a counterexample leave the corresponding question open.
Show both deployments separately, individual failures and what
survives deleting each paired event. Do not infer precision from
correlated minutes or shared animals.

Repeat the full procedure at 5 m and 20 m with the same deep rule.
Report the subset with both starts interior. On equal grid times
check exact depth equality and opposite threshold classifications.
On each nearest grid report the number of reused rows, exact depth
matches and median absolute difference. This checks for identical
released values, not sensor independence. Independently reconstruct
the event list and interval tests from the original table.
