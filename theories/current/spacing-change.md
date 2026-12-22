# T-526 · Does a larger change in spacing precede a larger change in another voice?

**Inconclusive.** Across six dates, knowing how much the other voice
changed reduced mean absolute error from 3.053 to 2.917 points. That
saved 0.135 points against the [planned](../../experiments/spacing-change-plan.md)
minimum of 0.5. Even the largest date-level gain was only 0.431.

[@Oyshoboy, PR #526](https://github.com/DenisSergeevitch/whales2human/pull/526)
with OpenAI Codex · [Replay and misses](../../experiments/README.md#spacing-change)
· [Shared rhythm](shared-rhythm.md)

## What changes?

For the first three gaps of a coda, take the population standard deviation
as a percentage of the mean (CV). Scaling all three gaps equally or
reordering them leaves CV unchanged. Moving from 20 to 5 counts as a
15-point change, just like moving from 5 to 20. We forecast **how far**
B moves from B's previous spacing. This differs from forecasting the
level of unevenness ([T-52](../failed/regularity.md), [#264](https://github.com/DenisSergeevitch/whales2human/pull/264)),
the direction of a [rhythm shift](reciprocity.md) or a change in
[duration](https://github.com/DenisSergeevitch/whales2human/pull/73).

Use the seven development dates of Sharma et al., DSWP and Project CETI's
[S01](../../SOURCES.md#s01-dominica-dialogues) dialogues. These are
previously studied recordings, so all results are exploratory. At local
role 2's fourth click plus 2 ms, compare it with that role's last opening.
Both its prior and role 1's prior opening must start in the preceding
20 seconds and reach four clicks before A. Exclude B clicks from A onset
through decision. Issue once per prior B. Score only the first marked B
start 0.25–8 seconds after decision, never replacing an early start.

The comparison already knows A's current CV, B's prior CV, both lags,
recent activity and the spans and coarse spacing classes of all three
openings. Take the median absolute B change among the nine nearest cases
on other dates. Add a fifth of the difference between A's absolute
change and the neighbors' median A change, flooring at zero. Hold out
each date in turn. Average absolute errors by date, then weight dates
equally. Zero change alone scored 3.901.

| Date | Issued | Scored | Baseline | With change | Better | Gain after dropping date and refitting |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 10 | 8 | 1.905 | 1.475 | 6 | 0.083 |
| 2014-04-24 | 1 | 0 | — | — | — | — |
| 2014-04-29 | 3 | 2 | 1.942 | 1.823 | 1 | 0.149 |
| 2015-03-02 | 62 | 32 | 5.164 | 5.004 | 17 | 0.054 |
| 2015-03-19 | 10 | 7 | 4.236 | 4.131 | 4 | 0.099 |
| 2015-03-26 | 23 | 13 | 1.988 | 1.921 | 6 | 0.107 |
| 2015-03-31 | 12 | 5 | 3.080 | 3.149 | 3 | 0.213 |
| Total or equal dates | 121 | 67 | 3.053 | 2.917 | 37 | |

Three of 64 date sign patterns matched or exceeded the gain. This is
descriptive given shared training sets, possible repeated whales and
just two examples on one date. The 30 worse predictions include S01
lines 1018, 1021, 1022 and 1023 (old A, prior B, A, return).
A changed by 11.68 but B by only 1.39. The forecast rose from 4.64
to 6.40. On lines 986–988 and 990 the same adjustment helped, moving
from 2.76 to 5.27 when B changed by 10.92.

## Can timing or repeated examples explain the gain?

- On 58 trials where both A openings stayed in the same coarse class
  (longest gap above 1.5 times shortest or otherwise), error fell from
  2.988 to 2.891. With at least one second of lead, 50 trials gave
  3.332 vs 3.204. Both use unchanged fits.
- On 54 movable trials from five dates the gain was 0.136 vs 0.022
  after moving A changes one trial forward within recording and refitting.
  In a [follow-up](../../experiments/spacing-change-audit.md), 158 of
  999 random rotations did at least as well as the actual pairing.
  Some short groups stay fixed. Rotation can detach changes from their
  component CVs, so this is a timing check without a calibrated null.
- The 67 trials used 241 distinct rows in 29 recording labels. Keeping
  only the first scored trial per label gave 3.498 vs 3.263. Equal
  label weights within dates saved 0.147. Labels can split encounters.

## Does prior movement account for the gain?

The primary comparison omitted movement. In a [post hoc check](../../experiments/spacing-change-audit.md#movement-comparison-after-publication)
we added earlier pressure, pitch and their five-second changes to both
forecasts using Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture).
Five 106a decisions (cue lines 3216, 3229, 3231, 3233 and 3235) fell
after the tag release cutoff. Treat their original role 1 labels as
particularly uncertain. The frozen analysis retains them.

On the same 62 covered returns the cue reduced error from 3.2041 to
3.0449 without motion and from 3.2042 to 3.0567 with motion. Adjusted
gains in table order, skipping April 24, were +0.522, −0.022, +0.114,
+0.238, +0.160 and −0.126. The average saving of 0.148 still fell
short. Tag movement is a proxy conditional on correct wearer assignment.

## What remains uncertain?

One view per date leaves 2,491 of 3,030 annotated calls, 13,973 clicks
and 103 REC labels. The six spent dates stayed out. Of 1,033 role 2
starts, 60 failed gap requirements and 77 had competing marks. Another
355 lacked history, 280 had B underway, seven had incomplete openings,
14 had invalid prior gaps, 48 prior collisions, two prior credit disputes,
one possible prior echo and 68 reused an issued prior. Of 121 decisions,
ten lacked a later B in the excerpt, 14 were early, 22 late, seven had
target collisions and one failed gap limits. Missing labels say nothing
about silence.

We used decimal timestamps in 100 ns units for arithmetic. Actual
precision is unknown. The 2 ms screen checks competing click marks
and similar three-gap openings within a second on the same recorder.
Another tag's same-day role 1 match vetoes B retrospectively for credit
only. This conservative audit may reject genuine repeats. Neither role
is a verified individual. Echoes and already prepared calls remain
possible. Recorder time cannot establish direct paths or hearing.
Shared activity, motion and finer rhythm classes may explain the gain.

A separate local calculation scanned consecutive B pairs for the earliest
eligible intervening A decision and computed CV from sums of squares.
It recovered the same 67 line quadruples and targets within 0.000005
of printed values. This checks arithmetic on reused data.

The next test needs fresh dates with synchronized tags, verified callers,
arrival delays and continuous coverage. Freeze the same adjustment and
minimum gain against a baseline also matching prior B changes, movement
and detailed rhythm. Require improvement over local rotations on those
dates before attributing any forecast value to the specific preceding call.
