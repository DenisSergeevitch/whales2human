# A peak-count rule ran out of turns in three other videos

[T-3424 · #3424](https://github.com/DenisSergeevitch/whales2human/pull/3424) · @mussolene with OpenAI Codex · [retrospective plan](../../experiments/turn-context/plan.md) · [recount](../../experiments/turn-context/README.md)

**One false alarm, no agreed new turns in nine usable windows.** The other
17 windows could not answer this question. We cannot estimate how often
the rule detects a real turn. We set aside the perfect split in the original
six windows. Whether one whale responds to another remains open.

## Why the rule looked promising (75)

In [#3401](https://github.com/DenisSergeevitch/whales2human/pull/3401)
adding sound to visible movement increased mean squared forecast error from
0.25716 to 0.26397. Looking back at its 17 agreed windows, we knew the
approacher's prior tilt in 15. When it had changed there were no new
neighbour turns in 9 windows, all from Dominica. In the remaining six,
the three turns followed 22, 23 and 24 peaks. The others followed 14, 15
and 17. More than 20 classified all six correctly. Moving the counting
window three seconds earlier gave 5/6 and three seconds later 4/6.
The later window includes the outcome period. We chose the subgroup and
cut after seeing the answers. These are selected examples from
[S3424V](../../SOURCES.md#s3424v-turn-videos) and [S130](../../SOURCES.md#s130-mauritius-sparring).

## What happened on different uploads (76)

Use the first four seconds of each eight-second block to identify a pair.
If the left animal A has no clear change of tilt in the last three seconds,
predict a new turn by B in the next four seconds when the count exceeds 20.
Here A is the left member of the two largest visible bodies. The old
approacher role, anchor selection and camera channels do not carry over.
A position in a picture cannot identify the caller.

| Minimum spacing | Above 20 in all 26 | Above 20 in the 9 retained |
| --- | ---: | ---: |
| 25 ms | 10 | 3 |
| 80 ms, primary | 5 | 1 |
| 120 ms | 0 | 0 |
| 80 ms with possible copies removed | 0 | 0 |

All five primary crossings of the threshold were in the same edited upload.
They share a camera soundtrack. At 36 s there is
a cut, at 100 s the outcome is unclear, at 108 s both are moving and at
116 s the observers followed different neighbours. At 132 s neither saw
a new turn. Even that window drops out if both observers must agree on
B's earlier motion. The primary rule made 1 error in 9 versus 0 in 9
always forecasting no turn. Similar real pulses may fail the copy screen.
The camera may also pick up noise, other animals and underwater reflections.

## Could crossings supply the missing contrast? (77 and 78)

We looked again across the same 13 videos. Eight Codex observers in pairs
screened silent frames at one-second steps. They proposed approaches with
overlap or a change of order in projection. We reconciled the reports by
hand, including uncertain cases. Of 20 candidate windows, 7 had one
apparent turn, 3 had two, 3 had neither and 7 were unresolved. All seven
single-sided cases came from the same Dominica upload. Selecting them
already tells the observer that someone turned. A forced choice between
sides cannot validate the original forecast.

One pair accounts for two windows. In the [Dominica sequence](https://www.youtube.com/watch?v=RHSquCtlg8A&t=810s)
the outlines overlap near 812.5 s, separate visibly from 815.75 to
817.25 s and overlap again around 817.75 s. We checked frames a quarter
second apart and a second observer checked the same sequence. There
were 10 peaks in the three seconds before the second overlap. That count
does not score a turn. In Mauritius scene 7 the foreheads separate but
a jaw may still bridge the gap. A projected crossing cannot establish
depth, touch or intent. We lack a matched sample of parallel passes.

## What to measure next (79)

The [listener guide](../current/listener-summary.md) and
[ongoing-turn audit](../current/ongoing-turn-innovation.md) explain why
a movement already under way matters. The [dolphin comparison](rub-back.md)
asks about reciprocity. Our literature review suggests separating the
animal that approaches, the one presenting a body part and the one
making contact. [Macgregor](https://aquila.usm.edu/masters_theses/593/)
distinguished these initiation roles in dolphins. [Gero](https://dalspace.library.dal.ca/bitstreams/10ee017e-2a29-430d-82e5-385bdcac78a3/download)
found calves central to associations within sperm whale units. Neither
study assigns a meaning to the movements here.

On independent encounters, fix the roles before revealing the outcome.
Match earlier movement, visibility, group composition and opportunities
to meet. Include passes without overlap. Hold out entire encounters.
With synchronized hydrophones, test the direct versus reflected internal
pulse spacing from [#3412](https://github.com/DenisSergeevitch/whales2human/pull/3412)
as a consistency check on candidate sound paths before any forecast.
Compare with unrelated tracks of similar spacing and leave ambiguous
matches unresolved. That deep-water method has not been validated on
these near-surface camera recordings. A spacing match cannot name a whale.
