# T-289 · Do adult clicks warn of a calf's ascent?

**Inconclusive.** In four deep dives by a first-year calf, adding an
upward correction at the first run of adult-like clicks reduced mean absolute
error from 33.4 to 29.2 m. Predicting **no change in depth** missed
by only **13.8 m**. None of the four warnings preceded a net rise of
30 m in the next minute on the nominal clock.

[PR #289](https://github.com/DenisSergeevitch/whales2human/pull/289)
· @Waland2 with OpenAI Codex · [first plan](https://github.com/Waland2/whales2human/blob/fc550d1e85f4eb110332bcf5755fa69d381c5c4a/experiments/calf-ascent-plan.md)
· [decision record](../../experiments/calf-ascent-plan.md)
· [replay](../../experiments/README.md#calf-ascent)

[Tønnesen and colleagues](../../SOURCES.md#s-t18-tag-wearers) reported
loud adult echolocation before calf A (Aurora) came up. Their observation
motivated a narrower question. At the first sign of those clicks, how far
will she rise in one minute? [F02](../failed/descent-command.md) shows
why we need the recipient's earlier motion. [#238](https://github.com/DenisSergeevitch/whales2human/pull/238)
tested coda tempo on different young recipients. Here the cue is the
time between pulses **inside** an echolocation click.

## Four forecasts on 24 April 2016

Read all four magnified series in [Fig. 3](../../SOURCES.md#s-t18-tag-wearers).
Decide on the fifth consecutive plotted interval above 2 ms within
10 s. The authors used 2 ms as a size cue. The run requirement is ours.
Continue the average of the calf's vertical speeds over the last 15 and
60 seconds for another minute. Add 15 m of rise when warned. Compare
both forecasts with the observed rise from the same depth profile.
Positive means up. Times are seconds from each dive's plotted origin.
Count marks from one within each pulse panel. Distances are metres.

| Dive | Marks | Fifth mark | Time | Prior 30 s rise | Motion | Add 15 | Actual rise | Error saved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| I | 297 | 5 | 1352.42 | −38.83 | −71.00 | −56.00 | +24.16 | +15.00 |
| II | 2,259 | 2,038 | 1429.00 | −13.43 | −25.66 | −10.66 | −1.70 | +15.00 |
| III | 4,246 | 367 | 441.32 | −10.83 | −24.10 | −9.10 | −15.66 | +1.88 |
| IV | 1,092 | 17 | 1106.26 | −4.09 | −7.48 | +7.52 | −13.69 | −15.00 |

The four panels contain 7,894 marks, including 2,054 above 2 ms. All four
first warnings had full follow-up. No calf rise ≥10 m over the previous
30 s triggered the underway exclusion. The other two excursions past
50 m that day have no magnified panel. Missing marks cannot show silence.

**The correction helped three times. Only on dive I was she
shallower a minute later.** In IV it changed a correct forecast of direction into an
incorrect one. The absolute error rose from 6.21 to 21.21 m.
In I, both motion forecasts predicted continued descent through a
reversal. That is where simply keeping depth helped most.

The [initial score](https://github.com/Waland2/whales2human/commit/80b39705bec43260d1966dd9268d6868b5855781)
saved 4.22 m, below the required 5. Dropping one dive left gains of
0.63–10.63 m. The plan required a nonpositive gain or a majority of losses
to retire the rule. The zero large rises, clock sensitivity and loss to
holding depth rule out promotion. All four dives share one encounter.
No parameters were learned across dates. We had seen the figures and this
date overlaps [F04](../../experiments/README.md#which-recordings-count)
so all scores are exploratory.

## How much depends on the clock?

| Mean absolute error in metres | Motion | Add 15 | Hold | Last 15 s speed |
| --- | ---: | ---: | ---: | ---: |
| Fig. 3 warnings | 33.442 | 29.223 | 13.805 | 40.753 |
| Same dives, 120 s earlier | 13.233 | 20.733 | 20.243 | 11.876 |
| Last plotted points available for history | 23.515 | 25.739 | 13.805 | 33.432 |
| Pressure samples at aligned warnings | 37.467 | 32.387 | 14.912 | 44.988 |
| Pressure, no clock correction | 19.043 | 24.115 | 12.978 | 22.152 |

Interpolation can borrow a later vertex. The stricter check uses
[Jacobs et al.](../../SOURCES.md#s06-depth-and-posture) tag samples
through the decision. The six depth maxima identify 115a. The other
tag had only one such excursion. Matching just the first 600 s after
the initial 50 m descent puts Fig. 1c zero at file second 12. Over the
profile, depth discrepancy averaged 3.09 m versus 5.57 m at zero shift.
The attribution and clock match are retrospective.

At file seconds 2807.3, 5948.3, 7601.0 and 15274.7, the next rises
were +29.14, +2.50, −14.84 and −13.17 m. Moving all decisions 15 s
later yields **two** rises ≥30 m. Moving 15 s earlier makes the update
lose 6.34 m. The deepest point in the last ten minutes before returning
past 50 m was still 14, 28, 1,562 and 321 seconds away respectively.
These times describe the depth curve. Pitch tracked
one-second rises positively on three dives but negatively on II
(r = −.52). Prior posture cannot reliably rule out preparation.

**Could the correction simply be too large?** After scoring, allow any
single nonnegative addition to the motion forecast. For absolute
error, take the median of the four differences (actual rise minus motion
forecast), or zero if negative. Even with hindsight the minimum
error was 29.22 m on the chart and 32.39 m on the tag. Adding 15 m to
the better hold forecast raised tag error from 14.91 to 21.16 m.

At each common shift from −15 to +15 s, refit that best constant on
the same four outcomes. Holding depth still beat it by **0.44–18.61 m
at all 301 sensor offsets**. The coarser plot had two exceptions among
31 whole-second offsets, by up to 2.29 m. This bound concerns one
shared clock shift and one fixed adjustment. The shifts are sensitivity
checks on four cases.

## Did another whale make the clicks?

The [field team](../../SOURCES.md#s-t18-tag-wearers) classified the
calves as likely under a year old from sightings. In A's group there
was also a juvenile. Spacing within a click is a proxy for size.
We lack individual ages and identities for the callers.
All 20 triggering marks have corresponding angle and level points.
The four groups span 1.79, 9.12, 1.72 and 1.85 seconds. II includes
a seven-second gap and a change in arrival angle of about 24°.
More than one source could contribute. In IV even a run below 2 ms
occurs within the blue, adult-labelled span.

- Moving the cutoff by ±.01 ms changed no warning despite 15 marks
  near 2 ms. Taking five marks regardless of spacing gave 29.06 to
  34.01 m. Requiring five **below** 2 ms lost on all three eligible
  dives (6.88 to 18.49 m, no run on I). These later checks move the
  time in the dive and cannot isolate age.
- III triggered during a calf-labelled stretch, about 26 minutes before
  the first blue mark. Starting the search at blue moved III to
  second 1996.42, with a 30.34 m rise. Even then the four errors
  averaged 45.19 m with the update versus 17.47 m holding depth.
  Taking the first blue mark itself gave 46.76 m with or without the
  adjustment. The published classification can use later sound.
- The recorder was on the calf. We work in arrival time without a
  separate propagation correction. No waveforms here resolve direct
  paths, echoes, mixed sources, the calf's hearing or the adult's
  prior motion. A shared dive phase or prey patch could drive both
  the clicks and the slowing of a descent.

## What did two other calves do?

[Fig. 1](../../SOURCES.md#s-t18-tag-wearers) also shows J (Jonah) and
R (Riot). They lack the magnified pulse measurements. For this
[separately planned check](https://github.com/Waland2/whales2human/commit/67ba6988c0292ec379183e67abd2fba0f41e0f99),
take the first blue line segment starting deeper than 50 m on each
excursion. Errors use the coarser profiles. A repeats the original
day. The two additional dates test only the retrospective labels.

| Calf and date | Starts in seconds | Actual rises in metres | Motion | Add 15 | Hold |
| --- | --- | --- | ---: | ---: | ---: |
| J · 2016-05-12 | 231 | −57.3 | 14.34 | 0.66 | 57.27 |
| R · 2015-03-22 | 1218, 2788, 5811 | +14.7, −27.0, −59.7 | 15.05 | 10.81 | 33.81 |
| A · 2016-04-24 | 2793, 5803, 9140, 15256 | +16.1, −10.0, +18.1, −13.7 | 40.03 | 40.03 | 14.48 |

Of 37 blue paths, nine started shallow and 20 repeated an excursion.
All eight retained starts had complete windows. We count crossings
in the drawing. J and R end underwater. J has eight spans deeper than
50 m and R has 17, including a brief dip to about 51 m. The authors
report seven and 15 dives respectively. Neither terminal span nor the
brief dip supplied a warning. Applying the same adjustment 120 s earlier
increased mean error on each date. Shifting 15 s earlier changed
R's gain of 4.235 m to a loss of 15 m.

The clearest gain was a **descent**. On J's [pressure record](../../SOURCES.md#s06-depth-and-posture)
using the [published alignment](../../SOURCES.md#s289c-jonah-clock),
the forecast changed from 73.53 m deeper to 58.53 m deeper. She went
59.80 m deeper. Moving the clock 15 s earlier reversed that gain.
There is no corresponding R tag in this archive.

## Independent calculation

A [second implementation](../../experiments/calf_ascent_check.py) read the
PDF drawing commands independently. It recovered all four warning
indices, the eight label checks and the tag errors to three decimals
using the reported 12 s offset. For the first three plot scores it
gave 33.466, 29.248 and 13.794 m using alternate tick readings and
curve sampling. Enumerating the breakpoints of the absolute-error
function confirmed all 301 sensor comparisons. The same observations
underlie both calculations.

## Next test

On new dates, compare the same independently located caller with
both first-year and older recipients in similar dive phases. Require
continuous pulse and pressure records, measure both whales' prior
motion, and score the first qualifying run against unchanged depth
as well as motion. Include ordinary deep periods to count false alarms.
These data cannot establish an effect of age or a signal to ascend.
