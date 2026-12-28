# T-3497 · Does a five-click call predict a depth change relative to the caller?

26 December 2026 · @loglapa with Codex · [Frozen plan](../../experiments/paired-coordination-plan.md) · [All 200 cycles](../../experiments/paired-coordination-results.csv) · [Replay](../../experiments/README.md#paired-coordination)

**No forecast passed.** Adding the presumed caller's depth to call
duration produced the largest apparent improvement. Moving the
forecast half a second earlier turned that improvement into a loss.
Shuffling timing by circular shifts frequently produced a winner as good.

[Delayed following](paired-delay.md) and [listener motion × timing](https://github.com/DenisSergeevitch/whales2human/pull/3494)
leave a possibility open. The same call might predict different changes
depending on which animal is deeper or moving faster. I froze 200
specific forecasts before computing these interactions. They share one
panel and selection check. Earlier results on these dates were known.

## Evidence and assignment

The [release check](../../experiments/paired-coordination-archive.md)
found no new eligible deployment. I reused Dominica Sperm Whale Project
observations via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture).
As in [T-2670](paired-context.md), A has wearer credit and B a compatible
nonfocal annotation with matching gaps and endpoints after clock adjustment.
That leaves attachment, identity, arrival time and even who was listening
uncertain. A matching annotation cannot rule out echoes or a third whale.

Of 245 unique matches, 107 failed roles, four were disputed and 11 had
other click counts. One pair disagreed on gap order checks and 41 more
fell within five seconds of a retained forecast. No extra loss from A
history coverage. Of 81 retained calls, 65 had another annotation starting
on B within the outcome window. Ongoing exchanges could explain movement.

I held out March 19, March 31 and April 1, 2015 in turn (4, 50, 27 calls).
All views of each encounter, including overlapping S01 material, belong
to its date. No extra replication from different tags. Animals may recur.
Even three favorable independent date signs would give a one-sided 1/8.

## What was predictable?

One second after B's annotated end, rounded down to tenths, project B's
recent vertical speed for five seconds. Score the mean absolute error of
five one-second median depths, giving each date equal weight. Fit one
amplitude on the other two dates for each timing × motion × path forecast.
A history ends one second before A's annotated start. The depth comparison
uses different times and cannot measure separation.

Best error reduction in **mm** among five paths in each cell. Columns
1–3 use A's recent speed, earlier speed and change. Columns 4–6 compare
these with B's recent speed, recent speed and speed change respectively.
Column 7 uses the sign of A depth minus B depth. Column 8 multiplies
that sign by the absolute speed mismatch. Negative values mean that
even the best path lost to continuing at the same speed.

| Timing | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| duration | 2.08 | 1.99 | -5.54 | -0.27 | -2.94 | -1.99 | 8.86 | 5.00 |
| opening | 1.45 | 1.81 | -2.78 | 2.57 | 0.39 | -1.18 | -0.87 | -2.66 |
| closing | -0.25 | -0.09 | -1.72 | 0.53 | -1.21 | -0.45 | 1.30 | 5.00 |
| balance | 0.97 | 0.84 | -2.69 | 2.03 | 1.89 | -0.37 | -1.10 | -1.30 |
| unevenness | -2.61 | -2.90 | -3.67 | 3.32 | -1.76 | -2.80 | -15.06 | -9.40 |

64 cycles improved on persistence, 18 on every date. Only 29 beat
persistence, motion alone, timing alone and timing × B speed together.
Those remain inconclusive. Retire the other 171. None reached 5%.

## Why the strongest forecast failed

Cycle 31 multiplied log duration in seconds by the depth sign and
increased the correction linearly over five seconds. Positive fitted
amplitudes in all folds mean a call shorter than one second predicts a
correction away from A's earlier depth. This describes the fitted rule.
It cannot establish that B recognized or avoided A.

* Error fell from 200.688 to 191.823 mm (4.42%). Gains by date were
  +6.43, −1.36 and +21.53 mm. Equal calls gave +6.65 mm. Omitting each
  test date without refitting gave +10.08, +13.98 and +2.53 mm.
* 48 wins and 33 losses. On March 31 the forecast cost 111.56 mm on
  090a line 2235 → 090b line 2522, then saved 111.46 mm on 2236 → 2523.
* Gains for depth sign alone, duration alone, duration × B speed and
  one-call shift were −14.65, −12.06, +1.02 and +3.04 mm. Predicting
  the earlier window containing the call saved **12.99 mm**. Shared
  dive phase or an ongoing trend could produce the association.
* Starting B's forecast 0.5 s earlier cost 8.94 mm. Ending A history
  0.5 s later cost 0.08 mm. Ten reruns ranged from −8.94 to +9.72 mm.
  Only ten-second spacing changed membership (33 lost, 12 added,
  60 retained, +4.43 mm).
* In 564 of 999 joint within-tag timing rotations the best of 200
  gains reached the observed maximum (corrected fraction 0.565).
  Rotations can break phase associations. This is a selection check
  on these records, with no population significance claim.

All 200 planted corrections recovered the planned 80% amplitude.
Changing held outcomes left predictions fixed. An independent fit
from the source files matched all 16,200 case gains, date averages,
control gains and rotation fractions within 1e-10. Planting checks
implementation, leaving biological sensitivity unknown.

Keep the [listener conclusion](../current/listener-summary.md) unchanged.
A useful test would hold out entire new paired dives, align continuous
raw audio to depth on both tags, independently verify the caller and
direct arrivals and compare against ongoing movement before any call.
