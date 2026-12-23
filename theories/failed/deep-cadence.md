# T01 · Two apparent warnings came before the same upward turn

When a whale held depth during a bout of calling, did a faster
rate of nearby codas predict it would start to rise? The proposed
increase in probability saved **.00201** in mean squared error
against a target of .01. Both hits pointed to one turn. Removing
it made forecasts worse. Four more dates provided no eligible
comparisons. Retire this adjustment on the available evidence.

[Plan, exceptions and decision log](../../experiments/deep-cadence-plan.md)
· [Replay](../../experiments/README.md#deep-cadence)
· [T01](../current/dive-intention.md)

## Why compare rates?

[@Takexito's #362](https://github.com/DenisSergeevitch/whales2human/pull/362)
found no rises in the initial 384 decisions. I checked three
unavailable tags in [review](https://github.com/DenisSergeevitch/whales2human/pull/362#issuecomment-7894825760).
The author's expanded check confirmed 12 positive decisions in three
runs, all on 2 March 2015. Eleven were from level movement. All 40
level times had a recent nonwearer coda. With no unmarked
comparison, holding depth and hearing a nearby series could not be
separated there. Here we compare the **change** in rate within
those marked windows. I already knew the rises and total counts
on their windows. This is exploratory.

Use [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues)
local roles on the receiving tag. B is role 1, the wearer. A is
any other role and can pool individuals. On 103a use
[Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
instead. The other roles are annotation assignments. Overlap, echoes
or changing visibility can alter apparent rates. The tables establish
neither individual identity nor attention.

## Fixed comparison

Use [Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture)
pressure and pitch on the same tag clock. Check every 10 s at
depth ≥50 m with 30 s mean downward speed from −.1 through +.3 m/s.
Use medians of the latest five native samples (12.5 Hz on 134a,
10 Hz elsewhere). Require at least one A ending in the past
30 s. At time t, count completions in (t−15,t] minus those in
(t−30,t−15]. At +2 or higher, add .15 to the probability of
a rise ≥10 m from present depth at any point in the next minute.
Cap probabilities at one.

Motion uses up to 12 earlier examples on the same tag matched on
depth, 10 and 30 s speed, pitch and its ten-second change. Context
also matches both 30 s coda counts. Use all prior deep examples
including movement outside annotated windows. A zero count means
zero marks. Match by scaled squared distance, earliest ties first.
Earlier predictions must be ≥60 s apart and finish their follow-up
by t−120 s. Use (rises+1)/(examples+2) with at least four examples.
These are controls for B's movement and calling. Unknown recording
coverage and shared activity can still influence both series.

| Tag, date | Grid | Edges or release | Shallow | Moving | Level without recent A | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 061b · 2015-03-02 | 3507 | 837 | 786 | 1521 | 323 | 40 |
| 097a · 2015-04-07 | 2658 | 151 | 436 | 1828 | 243 | 0 |
| 103a · 2016-04-12 | 4470 | 2283 | 453 | 1442 | 292 | 0 |
| 115b · 2016-04-24 | 950 | 629 | 4 | 261 | 56 | 0 |
| 134a · 2016-05-13 | 2618 | 118 | 1361 | 934 | 205 | 0 |

No date had a second annotated tag in the selected input stream.
No control shortage. Exclude terminal continuous time ≤10 m and
stop 30 s before the 061b release flag at 26830 s. The four dates
outside #362's first 16 tags yield **130** covered times after other
calls, none both deep and level. These dates have prior uses in
the project. The [later 19-tag version of #362](https://github.com/DenisSergeevitch/whales2human/pull/362#issuecomment-7895236112)
also includes 097a and 115b. The remaining two dates contribute
90 of the 130 times. There is no independent replication of the score.

## All five increases

For the single contributing recording, sw061b003, 2/5 increases
preceded a rise vs 9/35 other times. All times are seconds on the tag.

| Issue | Earlier → later count | Context → adjusted | Rose | Median within-click spacing by role (ms) |
| ---: | ---: | ---: | --- | --- |
| 15930 | 0 → 4 | .143 → .293 | Yes | 2 · 2.592 |
| 15940 | 2 → 4 | .214 → .364 | Yes | 2 · 2.592 |
| 17670 | 1 → 8 | .286 → .436 | No | 2 · 2.050 |
| 17680 | 5 → 7 | .357 → .507 | No | 2 · 1.892 |
| 17770 | 2 → 5 | .357 → .507 | No | 2 · 2.633 and 3 · 2.621 |

Motion scored .197449 and .194904 with the cue. Context scored
.194770 and .192761 with the cue. Adding .15 every time gave
.217806. Using the opposite rate change gave .202485. Moving the
30 s cue window back one second gave .200315. The timing margin
matters. Omitting each consecutive run in order gives savings of
+.00217, +.00230, **−.01081** and +.03199. The third run contains
both correct increases. Rotating flags within each run 9,999 times
gave mean error .194322 and lower tail .4215 with the original
included. Only two runs have both flag states.

| Challenge | Decisions | Increases | Context | Adjusted |
| --- | ---: | ---: | ---: | ---: |
| No rise over previous ten seconds | 33 | 4 | .150278 | .154304 |
| Omit shared click times within 2 ms | 36 | 5 | .197137 | .194905 |
| At least 60 s between decisions | 8 | 1 | .177934 | .194139 |
| Use S19A locally assigned roles | 40 | 5 | .194770 | .192761 |
| Any one role increases by ≥2 | 40 | 10 | .194770 | .192895 |
| A single active nonwearer role and increase ≥2 | 40 | 4 | .194770 | .189520 |

The last two checks follow the initial scores. A single local role
can still pool whales. Of 138 distinct nonwearer codas in the main
windows, 135 had a unique same-count S19A onset match within 1 ms.
All 135 roles agreed. Of those only two had median spacing of their
first three positive within-click intervals within .1 ms of B's
earlier median (3.100 ms, median absolute deviation .025, 263 rows).
The central half of A ranged from 1.992 to 2.650 ms. This difference
supports checking separate sources. S19A reuses these recordings and
role 2 itself spans quite different spacings. Incomplete S19A rows
110, 156, 182, 396, 465, 555 and 2860 were excluded. The alternate
061b calculation used 137 distinct nonwearer rows.

Could a smaller common adjustment help? On the five flagged cases
the mean residual (outcome minus Context) is .128571. This is
the best constant addition before clipping. It saves at most
5/40 × .128571² = **.002067** rounded up. At the smallest
increment that could clip any of these five, the three misses
already have probabilities ≥.928 and the gain cannot recover.

A second implementation starts from completed calls and directly
samples the native sensor arrays. It recovered the same eligible
times, 40 outcomes, flags and both forecasts. It also recomputed
the role checks. A useful next test needs different encounters with
several rises and non-rises at similar pitch, unambiguous calls from
one companion and enough time between decisions to avoid overlap.
