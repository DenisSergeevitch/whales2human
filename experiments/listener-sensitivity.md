# Measure how often a listener design misses a known effect

F05 · [#140](https://github.com/DenisSergeevitch/whales2human/pull/140) · @ormeilu · 2026-12-20 · [#1](https://github.com/DenisSergeevitch/whales2human/pull/1) · [#89](https://github.com/DenisSergeevitch/whales2human/pull/89) · [#106](https://github.com/DenisSergeevitch/whales2human/pull/106)

## Scope before implementation

Exploratory diagnostic after seeing the four F05 date totals and both events. Compare its published date-weighted Brier errors with constant zero and report missed events. Simulate clustered days under zero and positive added risk of a three-metre descent 20 seconds after a fast fifth arrival. Condition on eligible windows. Compare history against history plus tempo on held-out days, tracking support, false detections and misses under a declared decision rule. Expect greater sensitivity with more independent days. Shared daily risk is a rival. No real tags, new encounters or claim of power for the full F05 procedure.

## What the real counts show

[Four scored days](../theories/failed/fast-listener.md) had 13, 5, 7 and 12 windows.
Both events fell on the first. A constant zero forecast has equal-date Brier
(2/13 + 0 + 0 + 0)/4 = 2/52 = 0.03846154. Pooling windows would give 2/37. Both summaries
miss both events at the .5 threshold. History scored 0.05164771
and history with tempo 0.05166356. This post hoc diagnostic uses published
[S01](../SOURCES.md#s01-dominica-dialogues) and [S06](../SOURCES.md#s06-depth-and-posture)
summaries. The original prediction failed here. Generalization lacks support.

## Synthetic planning example

Python 3.11+, seed 140, 2,000 replicates per cell. Each independent day draws
a shared risk uniformly from 1%, 4% or 12%. Cycle through the four observed
fast/slow sample sizes. With probability .2 make all windows slow. Add 0, .1
or .3 absolute risk to fast windows. Draw conditionally independent outcomes.
These are illustrative choices, not estimates of whale responses.

Require events on two or more days and both tempos on two or more days.
On each held-out day compare the training event rate to separate tempo rates,
adding one success and one failure to each estimate. Call a detection only
when every training fold favors fast, the mean day Brier gain reaches .01,
and the one-sided sign tail for positive daily gains excluding ties is ≤.05.
This last screen is a heuristic because folds share training data. **It can
never pass with four days** since even four positive signs give a one-sided tail of
1/16 = .0625, above .05.
The original F05 plan used rotations, not this sign screen.

| Days | Detections at +0 / +.1 / +.3 | Unsupported at +0 / +.1 / +.3 |
| --- | --- | --- |
| 4 | 0 / 0 / 0 | 1134 / 738 / 335 |
| 12 | 0 / 2 / 103 | 70 / 9 / 0 |
| 24 | 0 / 2 / 230 | 0 / 0 / 0 |

All other trials missed the screen. At +.3 with 24 days, 230/2000 gives
11.5% detection with about .71 percentage points Monte Carlo standard error.
Zero null crossings still allow a one-sided 95% upper bound of
1 − .05^(1/2000), about .15%. Cells reuse draws across effect sizes.
This model omits motion, sensor error, selection and the F05 ridge fit.
For a real decision simulate those steps and the exact gates on development
information before testing reserved encounters. The positive controls in
#89 and #106 address different stimuli and observation windows.

## Check from the repository root

```sh
python3 -I experiments/listener_sensitivity.py
```

## Additional exploratory check after the sign screen

The sign screen cannot pass on four days. To check the actual F05 decision
rule, use the unmodified listener.py forecast, four synthetic days with the
published window and fast counts, seven independent standard normal history
columns and randomized fast positions. Hold out each date. Draw daily
baseline risk as above and add 0, .1 or .3 on fast windows using paired
draws across effects (200 replicates each, NumPy seed 140). At click five
the simulated target is a 3 m increase in depth by 20 seconds. Expect more
candidates with larger added risk. Shared daily risk can mimic an effect.

Apply the original support, gain, slope, deletion and 999 rotation criteria
from [the F05 plan](listener-plan.md). Report unsupported, qualifying and
other trials separately. Check a no-positive training fold and compare a
strong synthetic control to listener.py. This extension conditions on the
existing selection counts. It cannot evaluate recording quality, realistic
motion or the original selection procedure.

### F05 gates on four synthetic days

Run `python3 -I experiments/listener_ridge_check.py` from the root with NumPy
and SciPy (tested on Python 3.14, NumPy 2.5.5 and SciPy 1.18.1). Hold fast
counts fixed here. There are no all-slow days in this check. Earlier draws
and the sign rule are not reused. Stop at the first failed gate. Only trials
passing the gain, slope and date-deletion checks require rotations.

| Added risk | All gates pass | Supported, did not pass | Unsupported |
| --- | ---: | ---: | ---: |
| 0 | 0 | 85 | 115 |
| .1 | 10 | 125 | 65 |
| .3 | 44 | 137 | 19 |

Each row totals 200, including unsupported trials. The pass rates at .1 and
.3 were 5% and 22% (Monte Carlo SE 1.54 and 2.93 percentage points).
Zero passes under the null still allows a one-sided 95% upper bound of
1 − .05^(1/200), about 1.49%. The no-positive training fold forecast zero.
An artificial target equal to the fast flag passed with rotation tail .001,
matching the original score function. These rates are conditional on the
simulated design. Selection, movement histories and missing sensor data
would need separate calibration before planning a new field-data test.
