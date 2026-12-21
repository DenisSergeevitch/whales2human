# T-53 · Does a slower opening predict a return to shallow water?

**Adjusting the odds by tempo increased the average error.**
Submerged tag wearers returned to the top 10 m within three minutes
after **24 of 42 slower openings** and **0 of 9 fast openings** assigned
to another voice. But before using tempo, the movement and activity model
already put *all nine* fast cases at its lowest probability, 1/32.
For each of the nine, none of the 30 nearest examples on other dates
led to a return. Three slower openings shared that minimum and also had no
return.

At the fifth arrival, we doubled the model's odds of a return for spans
of at least half a second and halved them for shorter spans. This fixed
rule increased the error from **.17324050 to .18569036**, missing its [planned](../../experiments/resurfacing-plan.md) improvement
of 0.005 by a wide margin (gain −.01244986). We retire that update on these recordings. Whether tempo helps
**at comparable stages of a dive** remains open.

## Seven dates, 51 decisions

Brier score is the squared error of the predicted probability, averaged
within a recording date. Lower is better. Each date has equal weight
in the final score. The last column removes the named date from *both*
the comparison histories and the test, then recomputes the gain on the
other six dates. Positive gain favors tempo.

| Date · tag | Fast visits / decisions | Slower | History | With tempo | Gain without date |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 · 106a | 0/1 | — | .000977 | .000252 | −.014646 |
| 2014-04-24 · 114b | — | 1/3 | .001953 | .005922 | −.011752 |
| 2014-04-29 · 119b | — | 1/2 | .416504 | .426312 | −.010756 |
| 2015-03-02 · 061b | 0/3 | 8/19 | .197754 | .237587 | −.005639 |
| 2015-03-19 · 078a | — | 1/3 | .202474 | .324432 | +.010609 |
| 2015-03-26 · 085a | 0/2 | 8/9 | .191850 | .135699 | −.026414 |
| 2015-03-31 · 090b | 0/3 | 5/6 | .201172 | .169629 | −.021893 |
| **All** | **0/9** | **24/42** | **.17324050** | **.18569036** | — |

Four dates got worse. Flipping signs of whole date gains gave 87/128
arrangements at least as favorable. Only 12/51 forecasts could change
tempo under local circular shifts among eligible openings before spacing
(same tag, 10-minute blocks from file start). Of 999 draws, 636 matched
or beat the actual update, plus-one tail .637. These show fragility.
Seven reused days offer no assurance of seven independent social groups.

**Why did a rule that helped on 33/51 decisions lose?** Some wrong
forecasts became much more confident. On 19 March a slow opening at
dialogue row 1301 raised .594 to .745 and row 1417 raised .469 to .638.
Neither preceded a return. That day has three decisions and as much
weight as 2 March with 22. Dropping 19 March reverses the result.

At a .5 cutoff, history made 15 mistakes, tempo 14. Both missed returns
1960 and 2559. Tempo rescued 3561, 1710 and 1855 but introduced false
alarms 269 and 1417. Both forecast returns incorrectly at 594, 673, 717,
947, 1031, 1087, 1301, 1577, 2516 and 3548. Rows count the header as one.
The [replay](../../experiments/README.md#three-minute-returns) prints all
probabilities, outcomes and movement flags.

## What the comparison can distinguish

[Follow-up checks](../../experiments/resurfacing-checks.md) were planned
after seeing the primary result. Counting each decision equally still
gave −.007283 gain. Restricting to the three dates with both tempos
gave **+.015954** with equal date weights. Even there, **0 of 93**
same-tag fast/slow pairs agreed simultaneously within 10 m depth,
0.25 m/s vertical speed and 10° pitch. Pairs reuse decisions. We cannot
separate tempo from different stages of common activity by matching
these cases. Doubling the odds for *every* opening scored .186498,
close to the tempo rule.

Spacing also shaped the apparent split. Before requiring 185 s between
decisions there were 4/116 fast and 379/646 slow returns in overlapping
windows. Fast rows **463, 830, 1304, 1811** preceded four distinct visits.
All four lost their place to earlier slow decisions **445, 805, 1301,
1796**, respectively. An absolute rule that a fast opening precludes
a return already has counterexamples here.

| Challenge | Fast | Slower | History | With tempo | Gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| Exclude prior rise or tilt | 0/9 | 13/27 | .179602 | .207849 | −.028246 |
| Exclude interleaved clicks | 0/9 | 23/40 | .157709 | .172880 | −.015171 |
| Substitute alternate tags | 0/11 | 24/40 | .141484 | .136811 | +.004672 |
| Sensors one sample earlier | 0/9 | 23/42 | .184824 | .199174 | −.014350 |
| Remove possible second views, follow-up | 0/9 | 22/40 | .171202 | .187090 | −.015888 |
| Space training neighbors, follow-up | 0/9 | 24/42 | .153903 | .158158 | −.004255 |

We reapplied spacing after each exclusion. Of 51 original cases, 16
already showed upward motion or tilt by click one, including 12/24
returns. The veto used a trailing five-second rise ≥1 m or one-second
mean pitch ≥5° at any sample from five seconds before onset through
click five. Its absence cannot rule out preparation. Seventeen cases
had other clicks interleaved. Row 1923 reached the visit criterion at
exactly +180.0 s on the floored clock and missed one sample earlier.
Alternate tags (106b, 119a, 078c, 090a) reverse the gain but miss the
margin and share encounters. The last two checks remove potentially
repeated prefixes from eligibility and activity counts, or impose
185 s spacing on same-tag training neighbors.

## What was measured

- On one tag per development date, [Sharma et al., Project CETI and
  the Dominica Sperm Whale Project](../../SOURCES.md#s01-dominica-dialogues) supply 13,891 clicks
  in 2,453 annotated calls. Of 1,593 starts outside presumed wearer
  role 1, reject 271 short, 89 competing starts, 0 matching nearby
  prefixes, 115 click collisions and 24 without unique nonfocal support
  in [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment). Then lose
  28 without coverage, 304 outside the depth condition and 711 to spacing.
- [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture) supply depth and
  pitch. Require >10 m from five seconds before onset through click five,
  then test for 50 consecutive 10 Hz samples ≤10 m starting within the
  next 180 s. This measures shallow water. Breathing is unobserved.
- At each decision, find the closest 30 histories from the **other six
  dates** in depth, two speeds, pitch, pitch change, time deep and recent
  annotated activity. Among 15,558 eligible 10 s grid points across the
  seven tags, 1,451 led to visits. Use (neighbor visits + 1)/32. The
  [plan](../../experiments/resurfacing-plan.md) gives all scales. Grid
  points overlap and include times without annotated exchanges. Missing
  marks cannot establish silence or comparable activity.
- Role labels are local and retrospective. The second table shares
  recordings. As [#21](https://github.com/DenisSergeevitch/whales2human/pull/21)
  cautions, wearer attribution can fail. The clock measures arrival at
  the tag. Travel time to the animal, echoes, direct paths, hearing
  and sender motion remain uncertain.

[W02](../../discoveries/dive.md) followed the caller. [T01](../current/dive-intention.md),
[#1](https://github.com/DenisSergeevitch/whales2human/pull/1),
[#2](https://github.com/DenisSergeevitch/whales2human/pull/2),
[#14](https://github.com/DenisSergeevitch/whales2human/pull/14) and
[#30](https://github.com/DenisSergeevitch/whales2human/pull/30) concern
departure or posture on overlapping material. For a decisive return
test, seek independent, synchronized paired tags with both tempos
represented at comparable depths, speeds and attitudes before ascent.
The six later [spent dates](dive-state.md) were excluded.
