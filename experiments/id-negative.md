# The delay profile still helps after measuring pre-coda sound

@alitsvin with Codex · [#1412](https://github.com/DenisSergeevitch/whales2human/pull/1412)
· [Exploratory plan](id-negative-plan.md) frozen at 4f24b0060

**The size of the gain depends on the model.** Across six held dates,
balanced logistic regression scored 31.35% with rhythm and quiet
background, below the 37.86% from always predicting 5560. Adding the
delay profile raised accuracy to 67.90%. Rhythm plus profile without
background scored **72.12%**. The original 36.54-point increment
stayed positive in nine refits. With random forests the increment
was **7.63–11.15 points**. Acoustic evidence helped assign the
catalogue labels. Agreement cannot establish who called or heard a call.

## Sample and controls

Reuse [#1395](https://github.com/DenisSergeevitch/whales2human/pull/1395)
and [#1399](https://github.com/DenisSergeevitch/whales2human/pull/1399).
From 362 mono clips, the fixed linkage excluded 27 short, 47 weak,
30 ambiguous and one decoy failure. No cross-date PCM duplicate triggered
rejection. Dropping 26 unknown labels left 231 clips on nine dates.
Train on every other date. Require each scored label on two training
dates and at least two eligible labels per test date. This leaves 190
clips with 1,070 matched clicks and four scored labels. Forced choices
at clip end include a fifth possible prediction. No further abstentions.

B uses the median log RMS and six log spectral fractions from the quietest
15 of 30 ten-millisecond frames 50–350 ms into each clip. None of the
6,930 frames were silent. R uses click count and intervals. P uses the
30-bin 2–5 ms absolute autocorrelation profile. Fit scales and balanced
logistic regression on training dates only. The table gives errors,
then accuracy weighted equally across dates. The last three columns use
all frames for B as a sensitivity check.

| 2005 | Clips | B | R | RB | RP | RBP | B all | RB all | RBP all |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Jan 23 |78|78|42|63|15|25|78|56|24|
| Jan 26 |9|8|8|8|0|0|8|8|1|
| Feb 3 |47|24|36|26|17|17|23|21|15|
| Feb 7 |12|6|7|4|7|7|5|3|7|
| Feb 17 |16|16|12|16|8|10|16|12|10|
| Feb 18 |28|28|4|15|1|1|25|14|1|
| Accuracy (%) |190|18.34|38.84|31.35|72.12|67.90|21.87|40.77|66.97|

## Date sensitivity

Remove one date from both fitting and scoring, retaining all other test
rows. Feb 1, Feb 2 and Mar 2 contribute only to training. Each remaining
target still has training support. Ranges are sensitivity checks over
nine refits, in percentage points.

| Contrast | Change | Refit range |
|---|---:|---:|
| RB − R | −7.49 | −19.17 to +9.79 |
| RBP − RB | +36.54 | +17.79 to +43.60 |
| RP − R | +33.27 | +23.81 to +36.66 |
| RB − R, all frames | +1.93 | −16.96 to +14.90 |
| RBP − RB, all frames | +26.19 | +12.47 to +40.94 |

The profile clears the planned five-point threshold and positive refit
criterion. On Feb 7 it still increases misses from four to seven.
Background fails the criterion and its mean increment changes sign
when louder frames enter. Other calls may contaminate the pre-coda
interval. It cannot reproduce the focal click's path, directional
filtering or echoes. Acoustic features also contributed to catalogue
assignment. The next comparison needs calls independently localized
and recorded through multiple receivers.

## Post-score review checks

@DenisSergeevitch independently reproduced the original errors and
refits and identified the weak baseline. The [review plan](id-negative-plan.md)
at 34a84f99e recorded the reviewer's findings before this replay.
The most frequent training label was 5560 in every fold. Its errors
therefore also describe the fixed guess. The original peak detector
found at least one peak in **122/190** pre-coda intervals. Only **2/190**
had a peak center in a retained quiet frame. A peak need not be a
click. Quiet frames may include pulse tails, echoes and weaker calls.
No clips were removed.

| 2005 | Clips | Errors guessing 5560 | Clips with peaks | In quiet frames |
|---|---:|---:|---:|---:|
| Jan 23 |78|56|51|1|
| Jan 26 |9|9|2|0|
| Feb 3 |47|24|29|0|
| Feb 7 |12|3|2|0|
| Feb 17 |16|4|15|0|
| Feb 18 |28|28|23|1|

Keep the original folds, features and training-only scaling. Remove
class weights for both the logistic check and the random forests.
Use 300 trees, `max_features="sqrt"`, `n_jobs=1` and seeds 1–3.
Results are equal-date accuracy percentages and paired differences
in percentage points, computed before rounding.

| Model | B | R | RB | RP | RBP | RBP − RB |
|---|---:|---:|---:|---:|---:|---:|
| Logistic, unweighted |22.37|40.82|36.22|69.93|67.27|+31.06|
| Forest 1 |24.39|64.34|62.60|73.50|73.75|+11.15|
| Forest 2 |25.88|62.95|61.29|75.10|70.55|+9.26|
| Forest 3 |25.46|64.34|63.13|75.32|70.76|+7.63|

Errors in each cell follow the order B, R, RB, RP, RBP.

| 2005 | Logistic, unweighted | Forest 1 | Forest 2 | Forest 3 |
|---|---|---|---|---|
| Jan 23 |77/46/57/18/24|71/27/29/11/25|64/27/34/10/28|66/27/33/9/27|
| Jan 26 |8/8/8/0/0|8/7/7/7/6|8/7/7/7/7|8/7/7/7/7|
| Feb 3 |25/28/18/18/16|19/15/12/10/10|19/15/11/10/12|19/15/12/10/12|
| Feb 7 |3/4/4/7/7|4/3/3/1/0|4/4/3/0/0|4/3/2/0/0|
| Feb 17 |16/12/13/8/10|16/6/6/6/6|16/6/6/6/6|16/6/6/6/6|
| Feb 18 |28/11/19/3/3|28/2/6/0/0|28/2/7/0/0|28/2/6/0/0|

The reviewer's original forests (60.6–61.9% RB and 72.1–75.3% RBP)
used balanced class weights and seeds 0–2. Our replay used no class
weights and seeds 1–3. With the latter settings, the reviewer reproduced
the first two gains exactly. For seed 3 the newer scikit-learn run
gave +7.42 versus +7.63 points here, a one-clip difference.
The three seeds reuse the same
recordings. Neither the forest nor the peak check rules out a channel
effect.

## Replay

Use Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) and Paradise
et al. [S07](../SOURCES.md#s07-wham-clips), DSWP audio CC BY 4.0,
revision a2e5d6dd, mono WAVs 1–362. Follow #1395 for input layout and
environment (Python 3.8.1, NumPy 1.18.4, SciPy 1.4.1, scikit-learn
0.22.2.post1). Both scripts now ship in this tree. Use the merged
[#1395 waveform](https://github.com/DenisSergeevitch/whales2human/blob/6d7871564741a7cb2d294eda7d5488a2f1186626/experiments/id_waveform.py)
and [#1399 profile](https://github.com/DenisSergeevitch/whales2human/blob/c437bd7c450334a5200efdcc7a8bc8bb0f2f2104/experiments/id_pulse.py)
versions. The scripts verify input and parent hashes. The waveform
script uses this tree's matching helpers. The [runner](id_negative.py)
prints each deletion and the post-score checks. Run from the repository root.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_negative.py ../inputs experiments/id_waveform.py experiments/id_pulse.py
```

A separate implementation on the same extracted data reproduced the primary counts.
