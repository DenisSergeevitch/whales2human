# W02 · Could two overlapping calls have traded clicks?

**A single exchange cannot fix the sound miss.** Two exchanges can tie
the forecasts. The within-click pulse intervals favor the published
grouping. We could not authenticate audio for this instant, so the
[W02 score](dive.md) stays **43/45 for speed and 42/45 for sound**.

## One trip, two calls

On 2 March 2015 the [dialogue table](../SOURCES.md#s01-dominica-dialogues)
places both calls on sw061b003. A denotes row 1197, role 1, provisionally
the wearer. B denotes 1198, role 3. Only A is a [scored event](../experiments/dive-events.csv).
Time zero is A's first mark at 18852.6096 recorder seconds.

| Marks in time order | A1 | B1 | A2 | B2 | B3 | B4 | A3 | B5 | A4 | A5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Elapsed ms | 0 | 129.70 | 184.31 | 214.43 | 295.01 | 368.39 | 419.26 | 487.35 | 597.35 | 723.06 |

All five B marks lie between A1 and A4. The closest cross-series gap
is 30.1191 ms (A2 to B2). At the recorded A5, A's 723.0583 ms opening
predicts a short trip and its earlier 0.98069 m/s descent predicts a long
one. The [tag](../SOURCES.md#s06-depth-and-posture) returns to 10 m or
shallower for five consecutive seconds after **44 min 10.8 s**.
The [overlap study](../theories/current/offset.md) used this pair to
ask about timing. Here we test assignment sensitivity.

## What would change the score?

Keep all ten times, put five marks in each series and sort each by time.
Recompute descent at the assigned first click and depth, eligibility and
return at the assigned fifth. No fitting or reselection. The sound rule
predicts a long trip for a span **strictly below 500 ms** and the movement
rule uses descent **at least 0.9 m/s**. Each cell counts openings below
500 ms out of possible assignments. One exchange moves one mark each way.

| Starts held fixed | No exchange | One | Two | Three | Four | Five | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Both | 0/1 | 0/16 | 6/36 | 8/16 | 1/1 | — | 15/70 |
| A only | 0/1 | 0/20 | 10/60 | 20/40 | 5/5 | — | 35/126 |
| Neither required | 0/1 | 0/25 | 23/100 | 52/100 | 20/25 | 1/1 | 96/252 |

These are nested sets of hypothetical assignments. They do not estimate
error rates. The 252 assignments include the original and the complete
role swap. All remain eligible. Speeds range from 0.96960 to 0.98069 m/s
and depths at click five from 97.09 to 97.49 m. Return delays range from
2650.8 to 2651.2 s. The 156 slow openings keep 43 vs 42 hits. The 96 fast
ones give **43 vs 43**, also a tie with equal date weights. None puts
sound ahead.

With both starts fixed, every successful two-pair exchange gives away
**A4 and A5**. Keep either and the span reaches at least 597.35 ms.
Take any two of B2–B5 instead and the last mark comes no later than
487.3529 ms. For example, A1 A2 B2 B4 A3 lasts 419.2583 ms. If the
starts can change too, the 23 minimal switches give away A4+A5 (10),
A1+A5 (10) or A1+A2 (3). A complete role swap gives 357.6529 ms.
These bounds concern mark times. Swapping two entire caller labels is a
different failure mechanism from mistiming individual clicks.

If the **counts** are also uncertain, moving any one B mark to A gives
six versus four and a 597.3500 ms opening, still slow. Moving two to A
without giving any back makes seven versus three. All ten choices give
419.2583 or 487.3529 ms and a tie, including all six that keep both starts.
Moving one A mark to B leaves A with four clicks. Omitting the now
ineligible event leaves 42 vs 42 on **44** fixed events. No replacement
trip is selected. These cases do not justify changing the annotations.

## Which grouping fits the pulse intervals?

The [S19A](../SOURCES.md#s19a-retagged-deployment) and
[S81A](../SOURCES.md#s81a-april-annotations) copies shorten the recording
key to sw061b00. Each onset is unique on sw061b within 1 ms in all three
tables. Both copies agree exactly on the five within-click pulse intervals
(IPIs), coda numbers, local roles, onsets and inter-click gaps. They
share annotations and cannot independently confirm a caller.

| S01 | S19A | S81A | Coda ID | IPI range (ms) | Flanking S01 rows | Flanking median (ms) |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| 1197 | 1184 | 1179 | 6108 | 3.0167–3.0917 | 1188, 1199 | 3.0833 |
| 1198 | 1185 | 1199 | 6128 | 2.8667–2.9083 | 1195, 1202 | 2.8375 |

The ranges do not overlap. For each role use the ten IPIs of the nearest
preceding and following complete five-click calls with that role on the
same recording. Carry each mark's IPI with it and sum absolute differences
from its assigned role's flanking median. The published grouping gives
the unique minimum across all 252 assignments, **0.4125 ms**. The closest
fast grouping gives **0.9792 ms**, or **1.1458 ms** with both starts fixed.

This diagnostic can favor the labels for circular reasons. Annotators
may have used pulse spacing. Local roles need not track individuals, and
A's earlier reference is 789.351 s away in the previous annotated bout.
No IPI cutoff enters W02.

## Do the public clips contain the pair?

We could not verify the continuous sw061b003 recording. We checked all
1,501 [WhAM WAVs](../SOURCES.md#s07-wham-clips). Four contain only zeros
(377–380). For each of the remaining 1,497 use the broad filter in
[wham.py](../experiments/recipient/wham.py), sum channel energy and take
peaks at least 100 times the median, separated by at least 4 ms. Try each
peak as the start, requiring all other times within 2 ms of expectation.
A weak, masked or truncated click can defeat this screen.

| Template | Files with a match | Reversed gaps |
| --- | ---: | ---: |
| A | 4 | 12 |
| B | 33 | 41 |
| Both at the marked offset | 0 | 0 |

Only **1227.wav and 1255.wav** match both five-mark patterns separately.
The hits share the very same samples. Stereo frames 48911–253547 in
1227 equal frames 0–204636 in 1255, **204,637 frames at 120 kHz**. Both
patterns lie inside that common interval. Their starts differ by
**242.8 ms** instead of the annotated **129.7 ms**. The 113.1 ms
discrepancy rules out this proposed match under the timing check.
File overlap is a [known issue](../experiments/waveforms-report.md).

The [S2B library](../SOURCES.md#s2b-click-spectra) has all five spectra
for 6108 and none for 6128. No peak passed the
[existing spectral search](../experiments/recipient/README.md#rebuild-the-clip-index-from-sound)
for 6108 in the 165 eligible 120 kHz files. Both candidate files fell
in the excluded calibration block. A separate search of those 54 files
with the same thresholds also found no 6108 peak. The control recovered
all five spectra of 4987 (S01 58) in clip 1260 and its timing matched.
The control checks the procedure on a known excerpt. It cannot establish
coverage of the target.

The decisive next check is a blind re-marking on both channels around
18852.61–18853.33 s of the original tag clock, with enough context to
compare other calls. The current data leave missing clicks, echoes and
caller errors unresolved.

[Plan and follow-ups](../experiments/w02-measurement-plan.md#the-march-2-overlap-after-checking-the-single-mark-bound)
· [Replay](../experiments/README.md#w02-measurement-check)
· [Earlier measurement checks](dive-measurement.md)
· [PR #918](https://github.com/DenisSergeevitch/whales2human/pull/918)
