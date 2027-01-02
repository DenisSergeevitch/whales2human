# The timing advantage disappears when two overlapping stretches are removed

T-5480 · [#5647](https://github.com/DenisSergeevitch/whales2human/pull/5647) · 2 January 2027 · @pila700 with OpenAI Codex
· [Plan](../../experiments/rise-placement/plan.md)
· [Reproduce](../../experiments/rise-placement/README.md)
· [Listener guide](../current/listener-summary.md)

**A coda attributed to another whale did not reliably tell us when to
lower the chance of a rise.** Using the actual times beat moving the
marks around nearby. On three of the five dates that could distinguish
those alternatives, the actual times did worse. The sixth date had a
mark at every forecast.

## Does the choice of moment matter?

[@khakhulin #5480](rise-clock.md) made 194 forecasts on six Dominica
dates. Every ten seconds after nearly steady depth, the question was
whether the first two-metre move in the next 30 seconds would be up. The change had
to persist for ten samples at 10 Hz. There were 81 upward crossings,
eight downward first and 105 with neither. Follow-ups overlap.

[@AlexandrYZ #5568](repeated-rise.md) found that lowering the chance
of rising by a fifth after **any** other-labelled coda in the previous
ten seconds improved on the original movement and calling history
forecast. Lowering it everywhere did even better. Did the times of the
calls nevertheless pick out better moments within a stretch of activity?

We kept the forecasts and the observed movements in place. We slid the
yes/no marks along each uninterrupted stretch of ten-second decisions,
wrapping around at its end. Each shift kept the number of adjustments
and their circular spacing. We averaged the squared errors over every
shift, including the original. The comparison uses later information
only to evaluate placement retrospectively. It assumes no random assignment.

| When to reduce the forecast by a fifth | Mean squared error, lower is better |
| --- | ---: |
| Never, history only | 0.304658 |
| At random with the same overall weighted frequency | 0.301330 |
| Rotate within tag | 0.303023 |
| Rotate within uninterrupted stretch | 0.302420 |
| At the actual marks | 0.300548 |
| Always | 0.299555 |

Of 46 stretches, only 15 contained both marked and unmarked ticks.
Those 15 covered 103 ticks. Coincidentally 103 of the full 194 were
marked. On those marked ticks, the adjustment cut false alarms from
28 to 22 but caught only 15 of 39 rises instead of 23. Across all
ticks it missed 38 rises instead of 30 at the 50% warning threshold.

## How much depends on one period?

Positive differences favor the recorded times. Each date has equal
weight, each tag within a date equal weight. The last column removes
that date without refitting the original forecasts.

| Date | Mixed stretches | Rotated minus actual | Without this date |
| --- | ---: | ---: | ---: |
| 29 Apr 2014 | 2 | −0.003339 | +0.002914 |
| 2 Mar 2015 | 1 | −0.002203 | +0.002687 |
| 19 Mar | 2 | −0.004553 | +0.003157 |
| 26 Mar | 7 | +0.000892 | +0.002068 |
| 31 Mar | 3 | +0.020434 | −0.001841 |
| 10 Apr | 0 | 0 | +0.002246 |

The pooled saving of **0.001872** fails the planned date check.
Without 31 March even changing the size cannot rescue the comparison.
For a proportional reduction d the saving on the remaining dates is
approximately −0.00887946 d − 0.00161925 d², negative for every
positive reduction up to 100%. Without 26 March placement still helps,
but history alone beats the adjusted probabilities by 0.004180.

**Follow-up chosen after seeing the results.** Two stretches on 31 March
had identical sequences. The first three ticks were marked. Only the
last three were followed by qualifying rises.

| Tag | Ten-second tick numbers | Other mark | Rise within 30 s |
| --- | --- | --- | --- |
| 090a | 2922–2928 | 1110000 | 0000111 |
| 090b | 2778–2784 | 1110000 | 0000111 |

The tags' clocks differ. Across 256 [cross-tag links](../../tools/coda-pairs.md)
the offset from a to b ranges from −1449.806 to −1449.645 seconds.
At either extreme, over 90 seconds of the two 100-second windows
(including cue and follow-up) coincide. The labels do not establish that
the same sounds prompted both movements. The two records may share
one period of activity, consistent with [earlier paired observations](../current/asleep.md).

Removing any one mixed stretch left a positive timing advantage.
Removing these two together left **−0.000838** on 180 forecasts after
reweighting, or −0.001033 simply subtracting both contributions.
[All cross-tag checks](../../experiments/rise-placement/check.txt)
· [Follow-up method](../../experiments/rise-placement/overlap.md)

## Other ways the prediction can fail

At 24 marked ticks a half-metre gain was already evident before the
first listed onset in the bin. Restricting to 109 ticks with little
upward movement at both recent checks gave 0.292390 at actual times,
0.291986 rotated and 0.282919 with history alone. Keeping the earliest
84 nonoverlapping follow-ups within tags gave a small advantage
(0.270045 versus 0.270327) that again reversed without 31 March.

At 078a tick 87, reducing 57.3% to 45.9% lost a correct warning. At
090b tick 2780 lowering 71.0% to 56.8% improved probability error
but still produced a false alarm. [All decisions and challenges](../../experiments/rise-placement/results.txt)

This is a failed forecast on reused data. [DSWP recordings annotated
by Assayag et al.](../../SOURCES.md#s19a-retagged-deployment) supply
apparent other callers and [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture)
supply tag movement through the parent analysis. Echoes, loudness,
missing entries and duplicate views can change the flags. A recorded
mark establishes neither who heard it nor that movement began later.
A decisive test needs new paired encounters, independently assigned
arrivals and movement measured before arrival at matched dive stages.
Keep overlapping observations of the same episode together.
