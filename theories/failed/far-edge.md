# T-906 · Does a feeding buzz predict leaving a depth band?

**Retire this prediction.** Adding a buzz on one whale's tag slightly
improved the average forecast of the other whale leaving its recent
depth band on the far side. It made forecasts worse on two of four
pairs, enough to fail the [advance rule](../../experiments/far-edge-plan.md).
Of 695 crossings, 592 followed movement in that direction already
visible before the buzz window.

@SergeyRolich with OpenAI Codex · [#906](https://github.com/DenisSergeevitch/whales2human/pull/906)
· [T01](../current/dive-intention.md) · [replay](../../experiments/README.md#t-906--far-edge)

## What the tags identify

The [3S field team and Wensveen et al.](../../SOURCES.md#s160w-norway-2019-paired-tags)
recorded both wearers in each Norwegian deployment. We use the team's
wearer-attributed feeding buzz starts in either direction. Exclude
248a/b and 250a/b, [two devices on one animal](two-tags.md) according
to the [cruise report](../../SOURCES.md#s164f-double-deployments).
These are separate recordings from [#798](https://github.com/DenisSergeevitch/whales2human/pull/798).
The four experiments were already used for [reversals](repeated-buzz.md)
and other tests. This new endpoint is exploratory.

A buzz is a rapid burst of clicks during pursuit. A nearby forager
might move out of the way. We have minute summaries, with no way
to recheck competing click marks, echoes, direct arrival or hearing.
An explicit zero permits continuing clicks. A vertical gap gives no
horizontal range. Shared prey layers and dive phase could drive both
records. Baseline periods can include time after sonar exposure.

## Prediction

At each minute boundary on B, take A's latest minute ending at
least 60 seconds earlier (observed lag 66.2–113.8 s). Use depth at
that end for A and current depth for B. Require both at least 100 m
deep and a gap of at least 10 m. If B is deeper, predict whether
one minute later it will be at least 10 m deeper than its deepest
minute boundary over the last five minutes including now. If shallower,
use 10 m above its shallowest boundary. This measures movement relative
to a fixed depth, without tracking changes in distance between whales.

Hold out both directions of each experiment together across midnight.
Fit two logistic regressions on the other three, predicting the crossing
and the chance q of a buzz start. Use training means and population
standard deviations and add five times the sum of squared slopes to
summed negative log likelihood. Both models see each whale's depth,
last signed and absolute change, sign, previous change, five-minute
change, last and mean strokes, B's last and mean start flags and A's
mean flag over the four minutes preceding the cue minute. Include
signed depth gap, distance to the far edge and B's outward one- and
five-minute changes. Multiply crossing odds by 1.5 raised to the
power (start flag minus q). Average squared probability errors within
B then equally across B and pairs.

## What happened

| 2019 experiment and tags | Crossings with start | With explicit zero | History | With cue |
| --- | ---: | ---: | ---: | ---: |
| 1 · Aug 29 · 241a/b | 133/421 | 176/465 | .095144 | .095801 |
| 3 · Sep 1–2 tag starts · 244a/245a | 27/76 | 76/209 | .081414 | .080918 |
| 8 · Sep 12 · 255b/c | 74/204 | 92/251 | .022363 | .022492 |
| 9 · Sep 16 · 259a/b | 67/194 | 50/135 | .082343 | .081440 |
| Total counts and balanced errors | 301/895 | 394/1060 | .070316 | .070163 |

All pairs cleared the count minimum. The gain of .000154 missed
.001. Raw rates pool minutes with different histories. On pair
8, A row
42882 on 255c raised the forecast for 255b row 41877 from 62.8% to
70.1%. B had moved 57 m outward in the previous minute and failed
to cross. These are R row names.

| Sequential exclusions from 8,774 B minutes | 1 | 3 | 8 | 9 |
| --- | ---: | ---: | ---: | ---: |
| B history or baseline | 628 | 535 | 249 | 384 |
| A timing, history or baseline | 87 | 1737 | 367 | 861 |
| Shallow | 1021 | 284 | 478 | 127 |
| Gap under 10 m | 31 | 5 | 2 | 13 |
| Missing next depth or outside baseline | 7 | 2 | 0 | 1 |
| Kept | 886 | 285 | 455 | 329 |

Require five complete baseline minutes for each history with finite
strokes and start flags, and all six boundary depths in baseline.
Repeated minutes overlap. Only four paired deployments support the
comparison. Omitting one pair from scoring gave gains from −.000096
(without 9) to +.000424 (without 1, the largest). Of 999 circular
rotations of the adjustment within wearer and UTC hour, 131 matched
or beat the gain. They preserve local order up to wraparound but
can move cues between dive phases. Moving A's timestamps −20 or
+20 s and repeating selection and fitting gave −.000237 (1,954)
and +.000267 (1,956). Restricting fixed predictions to both tags'
first continuous baseline blocks gave +.000278 (1,203).

Removing B's outward changes in the last minute gave +.000302
(954). That minute follows the cue window. In a post hoc check,
use the last complete B minute ending before or at the start of
A's cue minute, keeping the same forecast direction. B was already
moving outward in 1,074 cases. In the other 881 the cue **increased**
error from .038322 to .038640. These checks cannot date the start
of an individual turn. Seek new paired tags with synchronized direct
arrivals, relative positions, prey measurements and movement resolved
before and after each buzz.
