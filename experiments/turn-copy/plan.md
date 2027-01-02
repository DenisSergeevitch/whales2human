# When copying A’s turn and aligning with A predict opposite sides, which does B follow?

2 January 2027 · @weals-theater with OpenAI Codex · T-3847 ·
Exploratory, [listener guide](../../theories/current/listener-summary.md).

Suppose A just turned clockwise but still points left of B. After a
buzz on A, does B's **next signed turn** favour clockwise motion
(copying the change) or a left turn (alignment)? [#3943](../../theories/failed/buzz-heading.md)
tested heading alignment and [#4308](../../theories/failed/relative-swimmer-turn.md)
measured separation. [#4919](../../theories/current/norway-opposed-heading.md)
compared A's heading with B's past. Here A's own recent turn and A's
heading must recommend **opposite** sides. I predict copying the turn
improves over both alignment and motion history, specifically after
a pursuit. Shared prey, habitual turning and B's own pursuit might
explain it instead. I read those results and the [Norway heading audit](../../theories/current/norway-heading.md),
used these encounters for other tasks and saw the schemas. No new
recordings or biological replication.

## Inputs and clocks

Check the two S2648R CC BY 4.0 adaptations at
`01ee382e385c68af7281b6ad3f9916368c184726` by SHA-256.

- [Headings](../tagged-course/norway/headings.csv.gz)
  `40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b`.
- [Audit](../dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz)
  `68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d`.

Use the six main groups and directions of the [#3943 plan](../buzz-heading/plan.md).
Hold out one complete group for each evaluation, including overnight
overlaps, tags, reannotations, pressure and sound versions of those
dates. Spent S148M, S160W, S299R and S429C views stay with their groups.
No S160W buzz indicators. Keep only these field assignments.

| UTC | A to B |
| --- | --- |
| 18–19 July 2005 | sw05_199a to b, b to c, c to a |
| 1–2 July 2017 | sw17_182a/b both ways |
| 5–6 July 2017 | sw17_186a/b both ways |
| 1–3 September 2019 | sw19_244a/245a both ways |
| 12–13 September 2019 | sw19_255b/c both ways |
| 16–17 September 2019 | sw19_259a/b both ways |

No 241b minute table, so the close pair is missing. No repeated
devices or tag 255d with broken depth. Round UTC epoch seconds
(start_utc and GMTtime) and durations separately, Python round on
float times 1,000. Keep the joint 2005 offset. Exclude missing or
nonfinite marks and nonpositive durations. Count distinct BUZZ starts,
without merging. Time in RC (regular clicks) is the length of the
union of intervals [start,start+duration) clipped to the window.
Treat these as retrospective labels available when they start, not
verified origins. A missing mark means unlisted.

## Cases

At each B minute end t take A's latest minute end u ≤ t−15 s, with
t−u <75 s. Require five consecutive completed minutes (60 s each)
ending at each respective cutoff with finite heading, pitch, least
depth and usability yes or care. Use all sessions. Require each
last minute's least depth ≥100 m and ≥10 s RC in the last **two**
minutes on each tag. For either tag, the last k minutes always end
at its own cutoff and exclude that cutoff.

The cue is any A BUZZ start in its last minute. Stale is the same
in [u−240 s,u−180 s). Drop if any A start in either window has
a B buzz onset within 1 s among B marks before t. Use the shortest
signed angle in [−180°,180°) on headings in printed tenths of a degree.
Let D be A's most recent heading minus its previous heading and H be
A's most recent minus B's most recent heading. Require **opposite**
signs and both absolute angles between 15° and 165° inclusive.
Determine eligibility before requiring B's next minute with valid
heading and pitch. Drop if unavailable. No other outcome screen.

## Prediction

Signed movement S from minute i to j is sin(heading j − heading i)
times cos(pitch i) times cos(pitch j), using degrees. This projects
body direction into the horizontal plane, reduces weight on steep
angles and gives clockwise movement a positive sign. Predict S for B
from the last to the next minute. Use the following features only.

- For each tag, latest depth, latest pitch, latest depth minus
  penultimate depth, latest depth minus first depth, S between the
  latest two minutes and between the two before that pair, seconds
  in RC and number of BUZZ starts in the five minutes, any BUZZ start
  in the last minute and in the stale window for that tag, and any
  sonar yes among the five minutes.
- sin(H), cos(H), t−u, absolute latest depth difference.

Fit ridge on all scored disagreements from the other groups, equal
rows, training population standardization with constants set to zero,
sum of squared errors plus 10 times sum of squared slopes, unpenalized
intercept. Compare this prediction with zero, and with the following
additions to ridge. Clip every final prediction to [−1,1].

1. Add 0.15 times sign(D) only after the cue. This is about a 9°
   change from level straight movement.
2. Alignment. Subtract the same term.
3. Ordinary copying. Add 0.15 times sign(D) times training cue
   frequency to all predictions.
4. Stale. Add 0.15 times sign(D) only after the stale cue.

Compare mean squared errors on all cases, equal rows within group
then equal groups. Require at least four groups each with five scored
cue cases and five without, else unresolved. Keep all scoring groups
in the comparison. The cue rule must beat history by 1% and beat
all alternatives overall with gains over history in at least four
groups. Otherwise retire this size rule.

## Challenges

Show all group scores, losses of eligibility and examples. Refit
after dropping each group and without care tags (199 and 182). Rebuild
with A marks and minutes shifted together by ±15 s and ±60 s per
directed comparison. Also refit once after dropping any case
with sonar yes on either history, and again on the original pool after dropping any B buzz in B's last minute.
A lead needs gain over history under every deletion and restriction
and both ±15 s shifts. Otherwise leave unresolved. Report ±60 s only.
Abstain in a sensitivity if fewer than three groups supply scores.

Use a second implementation to check the opportunities and primary
scores. Neither a known source, proximity, clock agreement nor
hearing is established here. Even five wins in six independent fair
groups occur 7/64 of the time and the fits share training. Test
predictive utility only, no absence claim or progress change.
The next test would need verified clocks, close tracks and direct
reception on B.
