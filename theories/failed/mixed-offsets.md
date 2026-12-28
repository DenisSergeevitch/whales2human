# Better tag choices can hide the wrong clock correction

T-2648 - @ivanbaluta - [#4296](https://github.com/DenisSergeevitch/whales2human/pull/4296)
- [Plan before fitting](https://github.com/ivanbaluta/whales2human/blob/3f2b6dfaa0b48b957379873ca610606bb9448c44/experiments/mixed-offsets/plan.md)
- [Replay](../../experiments/mixed-offsets/run.py)
- [Caller question](../current/click-maker.md#can-a-sensor-trace-check-the-names)

On 19 March, correcting artificially displaced search clicks improved
the choice between two recording tags by 7.45 percentage points.
**None of the 32 offsets was recovered within 100 ms.** Across
three dates, applying the same procedure to the original clocks
reduced accuracy from 61.87% to 56.84%. Leave the original times
alone in this setting.

## What the test knows

[T-2648](../../experiments/click-imprint/README.md#finding-the-time-of-a-train)
located 9 of 12 pooled lists with a known listing tag and aligned
training. [#4287](https://github.com/DenisSergeevitch/whales2human/pull/4287)
found that moving a correctly assigned train could make it look
like one from an outside list. Here we mix whole trains from
three lists, hide their labels and withhold sensor C. We know
the earlier scores. This is an exploratory test on the same
Dominica recordings.

Each side of a test interval gets a fixed time error per sensor.
We know the imposed errors for evaluation. The estimator only sees
the mean fit of the mixed trains at each candidate correction.
For each sensor, learn a template on the other half of the date
with its own aligned times. Fit one correction on one side of
this half, then apply it to the opposite side without fitting again.
Swap sides. The [split](../../experiments/mixed-offsets/plan.md#hide-the-lists-before-estimating-the-offsets)
leaves over 24 seconds between sides. The method requires the
recording afterwards.

## Four pairs of time errors

A hit leaves at most 0.1 s of the imposed error. Accuracy counts
the higher sensor score as the choice of list, with ties counted
as misses. Give A and B, sides, halves, shifts and dates equal
weight at each step. Counts below are unique test trains before
repeating the shifts.

| March 2015 | A / B / C trains | Hits | Uncorrected | Fitted | Exact undo | Gain in points |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 71 / 102 / 66 | 11/32 | 50.94% | 57.20% | 65.48% | +6.26 |
| 19 | 130 / 147 / 129 | 0/32 | 48.71% | 56.16% | 63.38% | +7.45 |
| 31 | 261 / 281 / 268 | 6/32 | 49.32% | 54.83% | 56.75% | +5.52 |
| All | 462 / 530 / 463 | 17/96 | 49.66% | 56.07% | 61.87% | +6.41 |

Each date contributes two halves, two directions, four pairs of
errors and two sensors. Leaving out one date gave gains of +6.48,
+5.89 and +6.86 points in table order. One of eight sign flips of
the three gains reached their observed mean. The offsets reuse
the same trains. There are only three date groups, with possible
repeat wearers.

| Fit on calibration side | Hits | Mean absolute error | A/B accuracy | A/B vs C AUC |
| --- | ---: | ---: | ---: | ---: |
| No correction | 0/96 | 2.075 s | 49.66% | 51.43% |
| Three lists | 17/96 | 1.899 s | 56.07% | 57.48% |
| Reverse the gaps | 18/96 | 2.677 s | 55.62% | 53.61% |
| Remove C | 17/96 | 1.399 s | 55.64% | 54.62% |
| Undo the known error | 96/96 | 0 s | 61.87% | 57.96% |

AUC is the chance that the larger sensor score ranks an A or B
train ahead of a C train in the same test interval, splitting ties.
Include even incorrect A/B choices here. Removing C during fitting
lowered the average error by half a second and left the hit count
unchanged. Reversing gap order preserved much of the accuracy
gain. Local activity and repeated rhythms could produce several
plausible peaks.

## Where the prediction failed

- The plan required at least 75% hits and a 25-point lead over
  reversed gaps. We got 17.71% and a **1.04-point deficit**.
  The accuracy gain cleared five points and was positive each day.
- Without imposed errors only 5/24 corrections stayed within 100 ms.
  Mean absolute displacement was 1.408 s. The accuracy loss of
  5.03 points exceeded the two allowed. Accuracy fell on every
  date, including 31 March (56.75% to 55.69%).
- With errors halfway between grid positions, 2/48 fits came
  within 100 ms. Mean absolute error was 2.056 s. Accuracy rose
  from 49.37% to 55.71% and AUC from 52.52% to 54.37%.

Two examples use imposed errors of +0.4 and -2.5 s. On 19 March
(first half, test early) the corrections were -1.2 and +4.8 s.
The errors left were -0.8 and +2.3 s. Accuracy rose from 44.61%
to 46.86% on 24 A and 53 B trains. On 31 March (first half, test
late) both errors vanished. Counting the two sensors together
after scoring, that was the only such pair within 100 ms out of 48.

The procedure measures recovery of added errors relative to the
archive. It cannot establish the true clock of C, separate drift
from sound travel, explain the earlier March 31 result or identify
a caller or listener. The next test needs a shared timing reference
independent of these clicks, with repeated reference events to
check drift. No new translation evidence.

## Reproduce

Of 1,687 eligible 48-click trains, 213 lacked a match and 19 of
the remaining 1,474 crossed the inner time guard. All 1,455 retained
trains appear on a test side once per challenge pair. We used the
078c list only up to its documented clock break. No new encounters.

Use the [T-2648 download instructions](../../experiments/click-imprint/README.md#inputs-and-commands)
with only `clall.txt` and the six 10 Hz MAT files for 061b/c, 078a/b and 090a/b.
See the [plan](../../experiments/mixed-offsets/plan.md#previously-seen-and-reused)
for clocks, source versions and credits. Dominica Sperm Whale
Project records, Marques [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
times, Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture)
accelerations and @yesetsissenov [S1821W](../../SOURCES.md#s1821w-wear-estimates)
wear limits. Keep inputs local. Python 3.12, NumPy 2.2.6, SciPy
1.15.3, from the repository root with D as in those instructions.

```sh
export OPENBLAS_NUM_THREADS=1
python -I experiments/mixed-offsets/test_method.py
python -I experiments/mixed-offsets/run.py "$D/S429C/clall.txt" --control
python -I experiments/mixed-offsets/run.py "$D/S429C/clall.txt" "$D/S06"
```

Expect six tests. Noise gave 0/96 hits and 48.58% accuracy.
Adding pulses gave 95/96 hits and 95.36% accuracy against 44.63%
uncorrected. Proceed only after `Control checks True`. The final
line `Observed checks False` records the failed prediction.
No manual scoring.

A separate implementation reproduced the controls and checked
counts, residuals and all four measures for 420 combinations of
date, split, challenge and rule. After scoring we clarified the
offset indexing and made a failed control exit with an error.
Replaying gave identical scores. No criterion changed.
