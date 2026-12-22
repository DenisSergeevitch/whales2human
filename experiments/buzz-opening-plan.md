# Does an unusually fast buzz opening forecast another whale's next opening?

20 December 2026 · @9yocat-rgb with OpenAI Codex · exploratory plan before scoring

Follow [T02](../theories/current/shared-rhythm.md) and
[T-119](../theories/failed/buzz-peaks.md). The same Norwegian tags appear in
[#101](https://github.com/DenisSergeevitch/whales2human/pull/101),
[#150](https://github.com/DenisSergeevitch/whales2human/pull/150),
[#234](https://github.com/DenisSergeevitch/whales2human/pull/234) and
[#236](https://github.com/DenisSergeevitch/whales2human/pull/236).
Here we forecast the **start rate** of a future feeding buzz before it begins.
I have read prior results, including the clock correction and partial-bin
warnings, the source paper and CSV headers. I checked timing and duration
fields for the layout on 199a. No rates from the files or scores examined.
These encounters have been used before. This cannot confirm a new effect.

## Forecast

A faster than expected start by A might signal a shared change in pursuit
conditions. B should then start faster too. The rival is persistence in
each animal's own behavior plus common depth, prey or dive phase.
Use [Isojunno and Miller, S101B](../SOURCES.md#s101b-buzz-tables), both CSVs
in the pinned Data Sheet 1. Use T-119's corrected recording origins from
[S148M](../SOURCES.md#s148m-norwegian-minute-records) and deployment windows
from [S101T](../SOURCES.md#s101t-paired-tag-times). Keep nights intact.
Train on 18 July 2005 (199a/b/c) only. Freeze code before scoring
1 July 2017 (182a/b) and 5 July 2017 (186a/b) together, both directions.

- At the **audited end** t of B's buzz P, forecast the first full half-second
  rate (Hz) of B's immediately next marked buzz starting in (t, t + 600 s].
  Require t and the measured target bin before the earlier 2017 detachment.
  This is a retrospective landmark. Auditing the exact end in real time
  may be impossible. No use of B's future onset, gap or quality to predict.
- Take the latest buzz on any other tag that ended 30–600 s before t,
  inclusive. Break end ties by smallest source key. Select before checking
  quality. Never substitute past a bad record. Tags separate sources without
  matching click times. The 30 s margin cannot establish reception or
  exclude echoes, competing clicks, missed marks or clocks outside that margin.
- For each opening use the first 0.500 s bin starting within [0, 0.500] s
  of audited onset, contained within its buzz up to 0.010 s rounding.
  Require a bin at onset, continuous coverage through this bin and unique
  assignment by tag and time. Round seconds to microseconds. Require finite
  nonnegative rate. Keep quality flags for a stricter check. No requirement
  on subsequent bins or movement of the target. Abstain on missing predictors,
  ambiguous windows or incomplete follow-up. Count missing targets separately.
  Never infer silence. Count one target per P, also count distinct A cues.

## Comparison and decision

Fit linear ridge with intercept, penalty 10 on slopes, population standardization
on complete training cases only. Own uses P opening rate, log duration, depth,
depth squared, mean vertical speed, log(1 + RMS dynamic acceleration), square
root of pitch variance and full-bin quality flag. Context adds the same A
features except A's opening rate, absolute depth difference and log seconds
since A ended. Fit a separate identical context regression for A's rate.
Add **one quarter of A's observed minus predicted opening rate** to the
context forecast for B. Keep predictions unrounded and unclipped. Also
score repeating P's rate. No tuning on 2017.

Primary score is mean squared error (Hz²), averaging cases within B,
then wearers equally within date and dates equally. Print all errors and
source locators. Require ≥30 training cases and ≥20 targets, both recipients
and ≥5 distinct A per test date. Below this, inconclusive. Retire this rule
if it fails to save ≥2% versus context on **each** date or fails to beat
own history and repetition overall. A candidate also needs positive savings
after dropping each distinct A, and an add-one tail ≤.05 against 999
rotations (seed 20261220). Cycle A rates in time order among unique cues
within tag and 250 m depth band. Move all uses together. Preserve B and
context. These diagnostics measure sensitivity, with only two test dates.

Challenge with ±15 s A clock shifts (reselect cases, keep fits), all three
opening bins passing the quality flag, earliest target per A, and restricting
to A finished before P began. Check if even the best nonnegative multiplier
of the same residual chosen with hindsight could meet 2% on each date.
Check assignments and scores independently from the CSVs. Stop after these
tests. A new prediction would need new dates with measured arrivals.

Run from the root with Python 3.11+ and NumPy. Download as in
[the parent replay](README.md#buzz-peaks-and-pitch).

```sh
python3 -I experiments/buzz_opening.py "$D/buzz.zip"
python3 -I experiments/buzz_opening.py "$D/buzz.zip" --test --details
```

## After training, before 2017

[Plan commit 9618bef](https://github.com/9yocat-rgb/whales2human/commit/9618befb64c0e2ca334260517d23f3b58c61e838).
On 291 training targets context scored 38.87195738 Hz², the fixed update
39.32027993. Keep the weight, eligibility and main decision unchanged.
The [source methods](https://doi.org/10.3389/fevo.2018.00200) sometimes
use a following pause to define the end. As an additional sensitivity
check, keep the same predictions but require at least 30 s from P's end
to the next marked onset. This tests whether a short delay could explain
the result. It cannot certify real-time availability. Print the subset
avoiding 2017 experimental runs from T-119 as well, from the earlier
of A and P onsets through the end of B's measured bin.
