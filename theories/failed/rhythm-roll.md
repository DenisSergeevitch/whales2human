# T-32 · Does a change of rhythm predict a larger roll?

**The forecast improved a little on all three test dates. Shifting the
rhythm changes to different calls did just as well.** A roll means
rotation about the whale's long axis. We asked how far its angle would
change over five seconds after another voice reached click four.

Imagine two sets of four clicks. If all three gaps double, the rhythm
stays the same by our measure. If one gap takes up more of the total
time at the expense of the others, the rhythm changes. We expected
more change to predict a larger roll by the whale wearing the recorder.

We compared successive openings assigned to the same non-wearer role in
[Sharma et al.](../../SOURCES.md#s01-dominica-dialogues). Both forecasts
knew how long each opening took, recent calling activity and how the
wearer was already moving, measured on [Jacobs et al. tags](../../SOURCES.md#s06-depth-and-posture).
Only the second knew how much the proportions of the gaps had changed.
We predicted the absolute difference in roll angle, so a roll out
and back could go undetected.

## How much did the timing help?

Mean absolute error in degrees, lower is better. The [plan](../../experiments/rhythm-roll-plan.md)
required a saving of at least **0.25°** at each stage with dates weighted
equally and an upper tail of at most 0.05 under rotations. A positive
gain favors adding rhythm. Gains use unrounded errors.

| Date | Cases | Large changes | Baseline | With rhythm | Gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| 16 Apr 2014 | 1 | 0 | 37.1960 | 37.9432 | −0.7473 |
| 24 Apr 2014 | 0 | 0 | — | — | — |
| 29 Apr 2014 | 14 | 1 | 10.8879 | 10.7862 | +0.1017 |
| 2 Mar 2015 | 162 | 20 | 13.3476 | 13.3236 | +0.0241 |
| **Development, hold out each date** | **177** | **21** | **20.4772** | **20.6844** | **−0.2072** |
| 19 Mar 2015 | 19 | 2 | 8.3095 | 8.3006 | +0.0089 |
| 26 Mar 2015 | 43 | 4 | 8.5051 | 8.4586 | +0.0465 |
| 31 Mar 2015 | 29 | 1 | 11.1760 | 11.0660 | +0.1100 |
| **Transfer, fixed development fit** | **91** | **7** | **9.3302** | **9.2751** | **+0.0551** |

On transfer 50 errors fell and 41 rose. The slope was positive
(+0.428° per training standard deviation). Omitting one test date at a
time left gains from +0.0277° to +0.0783°. But rotating changes within
recording and role gave a mean gain of **+0.0587°**. Including the
observed order, **535/1,000** arrangements did at least as well as
the real one. Only 22 blocks (74 rows) varied. The shifts keep the
fitted models and local cue distributions, so a recording-level advantage
can survive them. They need not preserve every change in activity.
This is a comparison with mistimed cues on the same dates.

On development, 2 March supplied 162 of 177 cases. Pooling cases gave
13.2878° → 13.2620°, reversing the sign. Refitting without 16 April,
29 April or 2 March gave gains of +0.3777°, −0.3189° and +0.2805°
respectively. Rotation with refitting gave −0.0143° on average and
911/1,000 at least as favorable (15 varying blocks, 171 rows).
Only three dates per stage carried any weight. This is exploratory
reuse of published encounters.

## Three cases to check

[S01 dialogue rows](../../SOURCES.md#s01-dominica-dialogues), header
counted as one. A large change redistributes at least 10% of opening
time. The forecast uses the continuous value.

| Earlier → current | Change | Baseline → with rhythm | Recorded roll | Why it matters |
| --- | ---: | ---: | ---: | --- |
| 2118 → 2119 | 0.388 | 8.72° → 11.81° | 20.96° | The largest transfer change saved 3.097° out of the entire 3.190° net saving summed over 31 March. The wearer had already moved 12.95° from one second before the onset through the deadline. |
| 1342 → 1343 | 0.163 | 13.10° → 13.92° | 5.60° | The wearer had moved only 0.53° in the prior five seconds. The extra information made the overestimate worse. |
| 1948 → 1949 | 0.155 | 14.59° → 15.48° | 7.09° | Another large change with an isolated opening and little prior roll. Raising the forecast again hurt. |

## Try to break the explanation

The [earlier tilt in F02](descent-command.md) suggests checking whether
movement preceded the sound. For the seven large changes on transfer,
mean displacement in the five seconds ending one second before onset
was 12.63°, followed by 15.38° in the target window. For 84 smaller
changes it was 13.82° then 13.21°. Development gave 10.61° then 13.04°
for large changes and 13.27° then 14.37° for smaller ones.

Each check below refits both models on the corresponding development
subset. The stability checks lack the planned support (only two
development dates and fewer than five large transfer changes).

| Restriction | Development N and error | Transfer N and error |
| --- | --- | --- |
| At most 5° in the prior five seconds | 69 · 14.3264° → 18.4695° | 28 · 7.0862° → 7.2980° |
| Also at most 5° from then to click four | 56 · 10.0767° → 12.2438° | 24 · 4.4830° → 4.7260° |
| Isolated openings passing the copy screen | 117 · 15.4813° → 15.5498° | 63 · 9.730070° → 9.730225° |

The isolated subset had five large changes on transfer. The fitted
slope fell to −0.0023°. The acoustic screen checks competing marks.
Missing marks can hide a caller or an echo.
[PR #21](https://github.com/DenisSergeevitch/whales2human/pull/21)
questions the role numbering. A post-score check against the explicit
[Assayag et al. flags](../../SOURCES.md#s14-retagged-dialogues) agreed
on 326/333 distinct development openings and 176/178 on transfer,
including both members of all seven large transfer changes. Nine
openings remained unresolved. They include row 3134, the only case
on 16 April. The tables share recordings and may share labels.

We measured the wearer's motion directly. The other voice is an
annotation that may pool several animals. Times are arrivals at one
recorder. Unknown travel paths, filtering, tag slip, steep postures,
the caller's movement and shared events limit interpretation. The
data cannot establish hearing, a response to click four or intent.

**Retire this particular forecast.** To test the idea again, seek
new encounters with synchronous audio and orientation on both animals,
independently verify the source and include many large changes during
stable posture across dates. [W03](../../discoveries/paired-starts.md)
concerns joint starts and remains unchanged. The concurrent
[PR #31](https://github.com/DenisSergeevitch/whales2human/pull/31)
tests five-click speed and a threshold for roll on overlapping data.

[Inputs and replay](../../experiments/README.md#rhythm-and-roll) ·
[Plan and decisions](../../experiments/rhythm-roll-plan.md) ·
[PR #32](https://github.com/DenisSergeevitch/whales2human/pull/32)
