# A second peak rejects extra detections but misses most planted delays

28 December 2026 · T-426 measurement check · @ormeilu with OpenAI Codex
for design, implementation and independent recount. Exploratory.
[First plan](plan.md) · [Later bound](bound.md) · [Output](results.txt)
· [Movement and hunting](../../theories/current/listener-summary.md)

The two-peak rule caught **36 of 100** and **39 of 111** quarter-cycle
delays on the two dates. Even a predictor allowed to see the future
and choose any period separately at every instant could catch at most
**70 and 74**, below the required 80% on each date. Retire this rule
for inferring a delay. There is no matched estimate of what the calls
predict.

## Measurement test

[T-132](../../theories/failed/pitch-delay.md) showed how an assumed
swimming period could produce apparent delay. [T-426](../../theories/current/stroke-pause.md)
and [its replay](../../theories/failed/stroke-replay.md) left open what
a late pitch crossing measures. Here the wearer is already moving.
From the last four confirmed maxima of its recorded nose angle,
predict the remainder of this cycle. If a click delays the rest of the
train by a quarter period, both of the next two maxima should run
late. A missed peak or a spurious one can corrupt their order.

We tested this on the recorded movement first, without selecting on
calls. Every ten seconds, check for three regular earlier intervals
and a phase from 0.2 to 0.8 of the period. On 119a, 4,138 grid times
lost 883 to coverage, 281 to short histories, 2,780 to irregular
intervals and 94 to phase. On 085a the corresponding counts were
3,792 less 388, 666, 2,547 and 80. Windows overlap. The grid measures
performance at these times, with no assumption that the whale was
undisturbed or that every peak records a stroke.

An alarm requires lateness between 1/8 and 3/8 cycle. Columns count
alarms from the first peak alone and from requiring both peaks.
Every intervention changes detections **after** peak extraction.

| Intervention | 119a first / both of 100 | 085a first / both of 111 |
| --- | ---: | ---: |
| No change | 10 / 4 | 7 / 3 |
| Delay by 1/4 period | 70 / 36 | 75 / 39 |
| Switch from no alarm to alarm with this delay | 66 / 36 | 74 / 39 |
| Delete next detection | 5 / 1 | 7 / 2 |
| Insert a false peak at the delayed target | 18 / 1 | 14 / 0 |
| Delay by 1/8 period | 43 / 30 | 54 / 30 |
| Delay by 1/4 and miss the first peak | 10 / 2 | 7 / 2 |

Checking a second peak cuts alarms in the insertion test from 32 to
one. But in the quarter-delay panel it drops another 34 and 35 cases
that passed the first peak. A further 30 and 36 missed at the first,
and one on 085a lacked two peaks. On a noiseless 5 s cycle both rules
caught the quarter shift and rejected both isolated errors. Losing a
detection can give exactly the same times as skipping a whole cycle.
These tests quantify the limitations of a peak list. They do not model
how a whale changes its motion, or measure sensor error rates.

### What does the second peak cost?

We counted new alarms separately after seeing the totals, before opening
the draft. Of 32 first-peak alarms in the insertion panel, 17 were
already on before insertion. The two-peak rule reduced **new** alarms
from 8 to 1 on 119a and 7 to 0 on 085a. Deletion produced 4 versus 1
and 7 versus 2 new alarms respectively. These counts compare each rule
against its own unchanged baseline. On 119a one deletion switched on
the two-peak rule where the first peak alone already raised an alarm.

For a real change in detection times imposed by us, the price was
**65 lost switches** out of 140. The second peak rejected 30 on 119a
and 35 on 085a. Neither date gained a switch. Thus 136 of the 211
planted shifts went undetected by the two-peak switch criterion.
The counts describe the chosen artificial errors. Their frequency
in nature is unknown.

## Can a different period fix it?

After those results we [specified a ceiling](bound.md). Give the
predictor both shifted peak times. A first peak at elapsed time x
from the last confirmed maximum permits periods from x/1.375 to
x/1.125. The next at elapsed time y permits y/2.375 to y/2.125.
Unless the intervals intersect, no single period fits both. Even
allowing all intersections and ignoring false alarms gives 70/100 and
74/111. This is exact for paired switches with unrestricted period.
At the largest feasible period one shifted peak is just 1/8 cycle
late. Before the imposed shift that peak is earlier than the band,
so the original record cannot raise a two-peak alarm. The independent
check verifies this witness at every feasible prefix. It uses future
information and cannot serve as a forecast. Keeping only periods consistent with the earlier rhythm and
phase gives 58/100 and 59/111. Either date alone fails. This bound
holds for the fixed peak order, intervention and alarm bands. It leaves
open methods that also change which extrema represent a stroke.

## What happened at the calls?

We granted the marked start and non-wearer role on the wearer's
recorder. On **29 April 2014**, 59 of 95 rows on 119a failed the
role screen and all 36 others lacked regular intervals. On **26 March
2015**, 203 of 436 rows on 085a failed role, 166 regularity, 58 history
length and four phase. All five survivors had two future detections
and no pending confirmation. The first arrived a median 0.149 cycles
early. On S01 line 1672, the first peak was 0.016 cycles late, the next
0.306 early. None raised either alarm.

**Zero matches** among 99 and 111 eligible grid controls after imposing
proximity, prior calling, depth, depth change, period and phase. There
is no error contrast, paired disagreement rate or evidence of absence.
Moving the motion query −0.5, +0.5 or −20 s yielded 4, 5 and 8 starts
on 085a, zero on 119a, still no pairs. At −20 s two first peaks raised
alarms, neither second peak confirmed. These placements use different
cases and cannot establish cue order. Future sample replacement left
the tested prefixes unchanged at the level of published pitch. As
[T-3903](../../theories/current/prior-orientation.md) illustrates,
this cannot establish that calibration itself used only earlier
sensor data. Native sensor preprocessing, attachment,
clock drift, echoes, shared activity and caller identity remain uncertain.
The [conflicting wearer labels](../../theories/current/ntp-rangefinder-controls.md)
on 119 preclude using two tags as identity proof. No arrival at an ear
has been verified. Neither recording supplies replication.

A next test needs independent fluke marks through missed or doubled
pitch peaks, alongside verified call arrivals. Check peak assignment
against these marks before reserving any new response outcomes.

## Replay

Use Python 3.14, NumPy 2.5.5 and SciPy 1.18.1. From the root, put
only the three indicated [manifest](../coda-in-progress/inputs.tsv)
files under DATA at their listed paths. No manual peak scoring.

* [S01](../../SOURCES.md#s01-dominica-dialogues) dialogues CSV, Sharma
  et al. (2024), DSWP collection and annotation, [Zenodo](https://doi.org/10.5281/zenodo.10817697)
  CC BY 4.0. Use the byte-identical pinned copy for roles and starts.
* [S06](../../SOURCES.md#s06-depth-and-posture) sw14_119a and sw15_085a
  prh10 MAT, Jacobs et al. (2024), [v2](https://doi.org/10.17632/msvscjgtfp.2),
  CC BY 4.0. Use pitch, pressure and sampling rate. See [plan](plan.md)
  for coverage and overlap with earlier analyses.

```sh
python3 -I experiments/peak-delay/score.py DATA --grid
python3 -I experiments/peak-delay/score.py DATA
python3 -I experiments/peak-delay/check.py DATA
```

The scorer verifies the files. The second program reads the raw angles
again, finds peaks with a moving maximum, tests the alarm in integer
units, tries exact rational endpoints for the ceiling and enumerates
all matches. Both gave the counts above and the same eligible lines
and residuals to rounding. This checks calculation on the same records.
