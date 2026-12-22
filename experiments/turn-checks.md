# T-13 · Checks after the first result

[Plan](turn-plan.md) at `e698357`, first implementation at `a1a6214`.
The forecast failed on S01/S06. Across seven dates the error rose from
7.020983° to 7.261514° (310 forecasts). All seven slow coefficients
were negative. Dropping April 24 reversed the loss to a 0.096167° saving,
still short of 1°. The settled subset saved 0.459294° in the opposite
direction to the prediction. Retain these results without retuning.

## How local is the comparison?

Two dates had no fast examples. A day-wide rotation can move a cue between
different activities. As an exploratory support check, keep the primary
sample and count how many fast forecasts have a slow forecast on the same
tag within 120 seconds of click five. Then require depth within 10 m,
pitch within 15° and previous 10 s turn within 10°. These are coarse
tolerances for comparable activity. Pair by smallest time difference
first, break ties by fast then slow CSV row and use each event once.
Show the row pairs, their slow-minus-fast future turns and the same
contrast for the ten seconds ending at first arrival. A difference
already visible earlier would weaken an interpretation as a new response.
Sparse pairs would limit what the regression can distinguish. This is
a retrospective overlap diagnostic, with no new forecast or decision cutoff.

Separately replay the primary score using only dates with both tempos
in training and evaluation. This tests the leverage of the two one-tempo
dates. Neither check can promote a reverse relationship on these same data.

## Follow-up frozen before reading the 2016 turns

@KarimovDev · T-13. Keep the failure at `f626070`. I saw the 310
predictions, the row 1777 counterexample, tag metadata, annotation schema
and related reports [#39](https://github.com/DenisSergeevitch/whales2human/pull/39),
[#59](https://github.com/DenisSergeevitch/whales2human/pull/59),
[#60](https://github.com/DenisSergeevitch/whales2human/pull/60) and
[#75](https://github.com/DenisSergeevitch/whales2human/pull/75). They
use related movement outcomes or different cues. One additional
deployment is separate from our training data but already used by others.

1. **Check movement in progress.** The original settled screen compared
   endpoints. A turn followed by a return can pass it. For each of the
   157 cases, require every pair of the 101 trailing one-second axis
   estimates in the ten seconds through click five to differ by less than
   the same 10°. Keep the original 5° condition, sample and lockouts.
   Count how many cross 10° entirely before click one, using only ticks
   strictly before onset. Refit the original two forecasts on the stricter
   subset by date. This is an exploratory sensitivity, with no new target.
   Separately, keep March 19 and 26 together in training or evaluation
   on the original 310 rows. The extra table identifies the same wearer
   on both dates. Retain equal date weights.
2. **Transfer the original models.** Fit the unchanged [plan](turn-plan.md)
   on all 310 S01 forecasts. Freeze the implementation before scoring the
   [Assayag et al. table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
   ([S19A](../SOURCES.md#s19a-retagged-deployment), sw103a only for new calls)
   with S06 v2 on 12 April 2016.
   Require role >1, Focal 0 and IDN 0 for incoming calls. Use all marks
   for conflict screening. Same prediction time, coverage, activity
   counts, exclusions and ten-second turn as before. No F04 dates.
   Require at least ten forecasts and three per tempo to assess transfer,
   otherwise inconclusive. Report both mean absolute errors, all misses
   and the range of savings deleting each recording label (REC) in turn.
   Rotate only the test tempo through all nonzero cyclic offsets against
   fixed histories and models. Count offsets matching or beating the
   observed saving. A useful result would need ≥1° saved, positive slow
   slope, positive savings under each deletion and an upper tail ≤.05
   including the observed alignment. A wrong sign or <1° with sufficient
   data fails again. Neither one date nor the stricter screen can overturn
   the initial verdict. Replay with `--followup --details` and check
   selection, angles and errors separately.

### Development result and transfer lock

The check planned in `2ec91e3` found 37/157 paths spanning ≥10°, including 35
already across that boundary before onset. On the retained 120 forecasts,
date-mean error fell from 4.394317° to 4.319137°. Two dates had just
one case each. Show the sensitivity to leaving out each date and refitting
as in the original plan. Holding out each known wearer on all 310 gave
7.063876° versus 7.322409°. No change to the separation of the 2016
deployment, the primary training set, or the forecast.
