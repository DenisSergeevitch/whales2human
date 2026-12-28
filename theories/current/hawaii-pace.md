# T02 | Does a second sonar train improve the next-click forecast?

[Follow-up [#3661](https://github.com/DenisSergeevitch/whales2human/pull/3661) on the same recordings](../../experiments/hawaii-aperture/) recovered no July paths. October's last B interval still won.

**Inconclusive across encounters.** In one Hawaiian encounter, moving
a forecast toward a second train's pace raised error by 0.902 ms.
The second encounter gave no eligible paths. This checks timing at a
receiver. Even distinct arrival directions cannot establish individual
identity or reception by another whale.

@TeaOwl used Codex to plan, implement and check this [shared rhythm](shared-rhythm.md)
test. [Plan](../../experiments/hawaii-pace-plan.md) 9fc25f3, detector
0805b90, [replay](../../experiments/README.md#hawaii-pace).
Unlike [#61](https://github.com/DenisSergeevitch/whales2human/pull/61)
on social call openings, here we use spatially separated sonar trains.
All six minutes overlap earlier work. In encounter 266 the
[F01 inventory](../failed/rapid-invitation.md#hawaii) includes October 28
20:40:27 UTC in its first set and 20:41:27 and 20:42:27 in its second.
In encounter 53 all three July 16 files (03:50:21, 03:51:21 and
03:52:21 UTC) match the [#55 manifest](../../experiments/pacific-arrival.sha256)
by filename and SHA-256. Count each encounter once across studies.
We test period attraction at any phase. #55 tested avoidance near projected
collisions and [#70](https://github.com/DenisSergeevitch/whales2human/pull/70)
uses level changes in Norway. No new biological replication.

## From sound to paths

[NOAA PIFSC HICEAS 2017, DCLDE release S08](../../SOURCES.md#s08-hawaiian-array)
lists species 46 for encounters 266 (October 28) and 53 (July 16).
Three consecutive minutes each begin at 20:40:27 and 03:50:21 UTC
respectively. The six simultaneous channels are one observation.
No local species label is guaranteed for every transient.

We averaged blocks of five samples, differenced at 100 kHz and located
channel 1 peaks above a local background floor. The pilot's 972
six-channel matches in the first October minute used a full-minute
ranking. We discarded this before scoring because it used future levels.
The frozen version uses the previous second. Normalized correlations
of a 0.5 ms waveform on the other five phones must clear 0.55 and
beat rivals outside 60 microseconds by at least 0.035 after rounding.

The detector checks spacing consistency within both triplets. Track a
click using delays on phones 2 minus 1, 5 minus 4 and 4 minus 1, with
40, 40 and 450 microseconds tolerance respectively. Across all nine
cross-history comparisons require at least 120 microseconds separation
on each short baseline with consistent ordering and 2.5 ms across the
long one. Reject nearly fixed offsets between trains. The rhythm filter
then selects histories for prediction. At crossings the next qualifying
pulse could belong to a different source. A moving reflection need not
have constant delay.

## Prediction and errors

At 30 ms after B, use its last two gaps and those of the latest qualifying
spatially separate A ending within the preceding second. Each gap must
be 0.3–1.5 s and within 20% of its train's mean. Predict the next detected
B within two seconds. Compare B's mean, moving one quarter from B's mean
toward A's, repeating B's last gap, and replacing A's mean by the prior
case's A mean within minute (wrap around). Rotation can use later data
and is only a control. Buffered comparisons rotate within the retained set.

| October UTC | Cases | B mean | Toward A | Last B | Rotated |
| --- | ---: | ---: | ---: | ---: | ---: |
| 20:40:27 | 407 | 161.539 | 160.250 | 157.228 | 159.890 |
| 20:41:27 | 419 | 143.012 | 143.262 | 138.169 | 142.244 |
| 20:42:27 | 438 | 139.163 | 142.723 | 134.007 | 140.415 |
| All, mean absolute ms | 1,264 | 147.644 | 148.545 | 142.864 | 147.292 |
| A over 200 ms earlier | 356 | 132.142 | 133.843 | 127.038 | 131.431 |

The two delay orderings give 146.382 vs 145.903 ms (618 cases) and
150.615 vs 149.308 (646). Dropping one minute changes the excess
error from −0.508 to +1.942 ms. Only removing the largest minute
reverses the sign. The required 1 ms gain and control wins failed.
The 1,264 distinct targets share histories and a single encounter.
Minute sensitivity cannot estimate between-encounter uncertainty.

## What was lost

October gave 3,179 matches on all six channels. Rival peaks removed
494 and geometry removed 94. Of 2,591 retained arrivals, 88 were near
file ends, 1,130 lacked B history, 27 lacked A, three resembled shifted
copies, one return was already underway and 78 had no detected return.
The original count of two missed 25 searches that stopped at the
one-second limit before the loop exhaustion counter ran. This
[correction](../failed/hidden-return.md) leaves 1,264 scored returns.
In 197 scored cases the next gap exceeded 1.5 times B's mean. Missed
clicks could inflate these errors. No inference of silence is possible.

July gave 19, 55 and 86 six-channel matches. Rivals removed 10, 17 and
42, geometry removed the other 9, 38 and 44. No errors are defined.
The metadata gives phone 1 to 4 spacings of 29.15 m in October and
38.30 m in July. Even at an assumed 1,500 m/s the latter can imply
25.53 ms at endfire, beyond our 25 ms search. This may affect coverage.
We left the detector unchanged. The ten-case, two-minute minimum per
date fails. Next, calibrate the array against known directions and
test on fresh encounters with independent tracks and continuous coverage.

## A counterexample checked at full rate

In the first October minute B at 48.08606 s returned at 48.52495 s.
Its mean predicted 430.865 ms, the observed gap was 438.890 ms and
moving toward A missed by 243.385 ms versus 8.025 ms. A's apparent
long gaps could themselves contain missed pulses.

For this largest loss, a post hoc 500 kHz remeasurement searched the
two short pairs separately. Uncentered windows gave some negative peak
correlations on the first pair. Removing window means recovered peaks
of at least 0.715. For A's three clicks the two delay ranges were
−206 to −204 and −216 to −210 microseconds. B's three clicks and return
gave +30 to +36 and +14 to +26. This confirms contrasting arrivals
in those windows only. The second triplet's windows use the approximate
long delays from the original detector. A separate integer calculation
from the seven timestamps per case reproduced every primary error and
the buffered averages. Neither check distinguishes all echoes from whales.
