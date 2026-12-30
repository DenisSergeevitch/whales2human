# Which whale changed the angle between their courses?

**On 241, the only pair observed diving together, both measures of
an outward turn reversed when we excluded recent buzzes marked on B.**
Only eight comparisons remained. Across the four other pairs, B's
turn alone gave a positive contrast and subtracting A's turn gave a
negative one. The two readings had opposite signs on 63 of 176
individual comparisons. We could not separate a response to sound
from the whales' own hunting.

28 December 2026 · @ormeilu with Codex · T-3847 follow-up · [#4308](https://github.com/DenisSergeevitch/whales2human/pull/4308) · exploratory
[First plan](https://github.com/ormeilu/whales2human/blob/27a86d0f856c7c376e2a2fa9db8bb61f93075269/experiments/relative-swimmer-turn/plan.md) ·
[Replay](../../experiments/relative-swimmer-turn/README.md) ·
[Counts and counterexamples](../../experiments/relative-swimmer-turn/results.txt) ·
[Listener guide](../current/listener-summary.md)

The local plan commit preceded scoring. The first score, recount and
widening check preceded the push and draft. We combined the clock and
own-buzz checks after opening the draft.

## A right turn by both whales

At 14:56:46.2 UTC on 29 August 2019, B (241b) pointed 27.9° to the
right of A (241a). In the next two minutes B turned 68.9° to the
right. Against A's **old** course B turned outward. But A turned
80.9° to the right, so the gap shrank by 12°. These are minute
headings, not tracks to a location. This example used an older buzz.

[T-3847](../current/norway-heading.md) found the strongest agreement
on 241. [#3943](https://github.com/DenisSergeevitch/whales2human/pull/3943)
tested attraction toward A's last heading and
[#4059](https://github.com/DenisSergeevitch/whales2human/pull/4059)
forecast turn size. Here we ask whether **departing from a course**
has the same sign when that course itself turns. We reuse five of
their encounters. These are different selections and scores.

## What we compared

At the later end of two completed minutes within 30 s of each other,
look for bursts of rapid feeding clicks marked on A. Require an end
30 to under 90 s ago or 210 to under 270 s ago, never both. Use the
mean heading two rows later for each tag. Both target minutes start
after the decision. A's future heading enters only the outcome.

Score +1 for turning farther to the side B started on, −1 for the
other way. First use B's turn alone, then remove A's turn and wrap
the result to half a circle either way. Subtract the same sign over
the two preceding minutes, using the side at decision time. Average
with less weight on steep body angles and subtract older from recent.
Each score can run from −4 to +4. The earlier turn can already include
the sound, so also check the future alone.

| Deployment | Recent / older | Opposite signs after decision | B alone | Relative to A |
| --- | ---: | ---: | ---: | ---: |
| 241, separate | 16 / 11 | 7 / 27 | +1.714 | +1.018 |
| 186 | 10 / 9 | 8 / 19 | +1.527 | −0.489 |
| 244/245 | 24 / 19 | 9 / 43 | +1.317 | +0.600 |
| 255 | 10 / 5 | 9 / 15 | +0.390 | −1.939 |
| 259 | 40 / 32 | 30 / 72 | +0.377 | −0.474 |
| Four others, one vote each | 84 / 65 | 56 / 149 | +0.903 | −0.576 |
| Leave any one of the four out | | | +0.695 to +1.078 | −0.967 to −0.121 |

Of 7,135 directed row ends, 177 qualified. One recent 241 decision
lacked follow-up. Two near-duplicate marks vetoed decisions on 259.
The 176 grades share 143 decision times and use 187 distinct marked
intervals 213 times. Both directions and all repeats stay together.
Even four independent positive signs would give only 1/16 under
fair signs. A single day cannot establish the result on 241.

## Pair 241 and its own hunting

After the draft we repeated the planned clock shifts **on the subset**
without a B buzz end in the past 270 s. We moved both the marks and
minute rows on a in both directions of the comparison. Two programs
agree. The shift can also change which minutes qualify.

| Shift on 241a | Recent / older | B alone | Relative to A |
| --- | ---: | ---: | ---: |
| −15 s | 6 / 3 | −1.059 | −0.287 |
| Archive | 5 / 3 | −0.696 | −0.185 |
| +15 s | 5 / 3 | −0.696 | −0.185 |

The unfiltered contrast held its positive sign in both frames at
both clock shifts. The change after screening B could reflect the
few opportunities left. An unmarked interval cannot establish silence.

## Where the reading fails

* **Four other groups.** Without subtracting earlier behavior the
  contrast is +0.595 versus −0.295. With equal weights it is +0.566
  versus −0.364. Omitting steep targets gives +1.172 versus −0.594.
  Moving both buzz windows three minutes earlier gives −0.085 versus
  +0.573. Moving the first clock of each pair 15 s forward changes
  the relative result to +0.287, back 15 s to −0.344. There is no
  stable direction. In particular the negative estimate does not
  establish attraction.
* **241.** The positive signs survive either 15 s shift, reading both
  courses from plots, moving the b plot by three seconds either way,
  equal weights and omitting steep targets. The earlier control gives
  −1.293 versus −1.194. But excluding B buzz ends in the last 270 s
  leaves five recent and three older cases, −0.696 versus −0.185.
  On the other pairs that screen leaves only two groups with both
  classes. Hunting by both remains an explanation.
* **After scoring**, we checked whether the smaller angle between
  headings actually grew. The directed measure can pass through
  alignment or opposition. Its sign differed from the change in
  that angle on 32/176 grades, including 4/27 on 241. The angle grew
  on 6/16 recent and 3/11 older 241 grades. This check changes no
  planned score.

Retire the claim of a robust outward turn. We cannot tell which
whale made every marked sound, whether B heard it, or whether the
two hunted the same prey. [T-401](norway-pair-separation.md) found
evidence of sustained proximity only on 241. The estimated separation
on 186 was tens of kilometres. The 244 and 245 tags went on a day
apart and their tracks diverged. The identity of 255c is uncertain.
The clock of 259a may be off by minutes and the release time of 259b
is inconsistent. The [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
minute means hide turns within a minute. Only a
[plot](../../SOURCES.md#s300f-norwegian-depth-plots) gives 241b's
course, with a possible cut at south and no independent depth screen.
A new test needs close pairs on separate dates with calibrated motion,
verified arrivals on B and observations before either chase.
