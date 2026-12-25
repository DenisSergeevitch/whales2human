# T-1163 · Does a buzz recorded on a calf's tag predict a larger roll?

**Retire the five-degree forecast.** Two of five adjustments helped.
Mean absolute error rose from **42.31° to 43.98°** with equal weight
per dive. The same adjustment at earlier comparison times also cost
1.67°. Shifting the assumed arrival two seconds earlier reversed
the sign. This single calf cannot settle whether calves respond.

@SergeyRolich with Codex · [#1163](https://github.com/DenisSergeevitch/whales2human/pull/1163)
· [T01](../current/dive-intention.md) · [plan and subsequent checks](../../experiments/calf-bank-plan.md)
· [replay](../../experiments/README.md#t-1163-calf-roll)

## What reached the tag?

The Dominica Sperm Whale Project recorded calf A on 24 April 2016.
[Tønnesen et al., S-T18](../../SOURCES.md#s-t18-tag-wearers) show
rapid feeding click sequences on the calf's own recorder. They
attributed buzzes using pulse intervals of surrounding clicks.
Figure 3 plots adult-attributed buzzes in blue in both the level and
arrival-angle panels. The panels show different measurements of the
same sounds. They are not independent detections. Exclude red calf
buzzes and other black dots as triggers.

We found no new public raw pair with verified direct arrivals.
The [Azores inventory](buzz-level.md#azores-buzzes-attributed-to-other-whales)
has counts without timed nonwearer labels. This calf recording is
separate from [#1156](https://github.com/DenisSergeevitch/whales2human/pull/1156)
but already used for [depth](calf-sonar.md), [click timing](calf-gap.md)
and [#300's pressure test](buzz-level.md#april-24--sound-on-the-calfs-recorder).
This is an exploratory new endpoint on one encounter. Keep all four
dives, 115b and possible reannotations together. No training or reserve.
Unlike [#699](../current/buzz-roll.md), the target is continuous
movement on the receiving tag independent of subsequent clicks.

Use [#300's extraction](../../experiments/buzz_arrival.py), grouping
blue level dots across gaps of at most two seconds. Dives I–IV
supplied 137, 0, 635 and 586 blue dots, giving 1, 0, 2 and 3 clusters.
All six first dots had blue angle support in the next two seconds
(44, 45, 12, 2, 71 and 19 dots). These are retrospective labels.
The assignment uses later information and cannot be made online
from the first dot. The study reports stereo audio at 120 or 125 kHz.
Raw samples, filter delay and competing peaks are unavailable here.
Neither echoes, clipping, masking nor mistaken attribution can be
excluded. The plotted marks support receipt at the recorder. All six
remain unresolved for direct arrival, hearing and adult identity.
Do not assign them to 115b.

## From the plotted onset to continuous movement

Use [Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture)
sw16_115a pressure, pitch and roll at 10 Hz. Align Fig. 1c to file
time on the first half of its depth trace as in #300. Adding 10 s
gave 3.05 m mean absolute discrepancy versus 17.02 m for the best
integer alternative more than a minute away, and 2.30 m on the later
half. The shared dive profiles, field assignment and 524–668 m
approximate decision depths support attachment in the windows.
Tag slip and subsecond alignment remain uncertain. A mark on the
calf recorder needs no extra modeled transit from an adult tag.

Issue two seconds after the first blue dot, flooring to 10 Hz.
Measure the largest absolute roll displacement from the starting
angle in five seconds, taking the shorter path around the circle.
Predict the preceding five-second excursion or add 5° capped at 180°.
A calf might bank to sample a pursuit. Shared prey, ongoing turns
or changes in tag orientation can also produce large excursions.

Match each case to an earlier time 15–60 s back in the same dive
using depth, signed speed, pitch and prior excursion, with the
[planned scales and exclusions](../../experiments/calf-bank-plan.md).
No assumption of silence. The comparison may still differ in activity.
For example the 15 s match had prior excursion 14.73° versus 37.54°.
All six had finite histories and follow-up. None were thinned.
Dive I's decision fell only 21.63 s into the zoom, short of 27 s
needed for a decoy and its history. Across all six pooled, error
was 40.69° with either prediction.

| Dive | Decision sample | Decoy lag (s) | Before onset | History | Next | Helped? |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| III | 92300 | 26 | 34.66° | 113.92° | 107.03° | No |
| III | 94132 | 17 | 44.55° | 58.95° | 8.03° | No |
| IV | 154886 | 15 | 23.94° | 37.54° | 165.39° | Yes |
| IV | 155656 | 46 | 16.55° | 46.33° | 24.83° | No |
| IV | 158224 | 18 | 13.29° | 9.34° | 27.13° | Yes |

Before onset uses five seconds ending 2.1 s before decision. History
overlaps it and includes the first two seconds after the mark. At
92300 much of the movement was already apparent by decision time.

## How fragile was the result?

- Keeping only III gave 28.91° → 33.91°. Keeping only IV gave
  55.72° → 54.05°. The earlier decoys averaged 36.68° → 38.35°.
  This fails the required 1° saving, two dive wins and decoy comparison.
- Rebuilding matches at −2 and +2 s saved 2.50° and −1.22°.
  Moving the clock two seconds earlier changed wins at cases one and four.
  At −5 and +5 s the savings were 3.33° and −2.50°. These are
  scenarios without measured clock bounds. A −5 s issue precedes
  the nominal arrival.
- The largest apparent roll reached 89.37° absolute pitch. Near
  vertical, roll can change sharply with orientation coordinates.
  A post hoc check under standard yaw-pitch-roll coordinates found
  76.63° maximum change of the vertical vector in body coordinates
  versus 165.39° roll. This measure ignores rotation about vertical.
  Removing both cases reaching 70° pitch left three and increased
  error from 35.29° to 37.79°.
- Smaller increases cannot save this sample. Before any prediction
  hits 180°, absolute loss is convex in a common added angle.
  The right slopes at zero are +1 and −1/3 by dive, averaging +1/3.
  Thus any positive addition through 66.08° increases the error.
  This bound was calculated after scoring.

A second implementation recovered the six first dots using the fixed
alignment, checked the five decoy choices and recomputed excursions
with circular trigonometry. It shares the plot calibration and cannot
validate the original labels. Next test independent calf encounters
with raw stereo signals, direct-path checks, calibrated body axes
and bounded audio-to-motion timing before evaluating a response.
