# Delay profiles predict catalogue labels on reused dates

@alitsvin with Codex · exploratory · [Plan](id-pulse-plan.md) at 17f542e48

**One delay was enough to match the profile.** On six held dates the
2–5 ms profile plus timing scored 72.12%. The [nearest single delay](#stronger-single-delay-comparison-after-review)
scored 73.64% with half credit for ties, and shifting the profile to
5–8 ms gave 72.49%. Neither the added complexity nor the chosen window
has a demonstrated advantage.

The original linear timing baseline scored 38.84%, close to 37.86% for
always guessing 5560. Adding the profile gained 33.28 percentage points
in that model. The [post-score checks](#nonlinear-timing-models-after-review)
gave smaller gains of 9.39 points with one nearest neighbor and
9.16–12.15 with random forests. The original linear model with timing
and one delay scored 55.58%. Moving the profile window 30 ms earlier
gave 35.29%.
These are forced choices at clip end. Acoustic variables including
pulse spacing contributed to the catalogue assignment itself. This
does not establish who emitted a click or which whale heard it.

## Denominator and errors

Reuse [T-1395](https://github.com/alitsvin/whales2human/blob/c9ee6374f7b2403bd139ad3f46ed9d5989c07e68/experiments/id-waveform.md)
unchanged. Of 362 mono clips, 257 matched catalogue rows after excluding
27 short, 47 weak, 30 ambiguous and one decoy failure. No exact cross-date
audio duplicates triggered rejection. Dropping 26 unknown labels left 231
clips on nine dates. Train on all other dates. Score IDs represented on
at least two other dates, requiring two such IDs on the held date.
This leaves 190 clips with 1,070 matched clicks. There are four scored
IDs and a fifth possible prediction (5130). Shared audio stays together.
These dates were held out for classifier fitting only. Previous detector
tuning and analysis used some of the same clips.

Each model includes click count and inter-click intervals. Cells after
the clip counts are **errors**, except the last column which counts
clips where odd and even matched clicks yield peak delays within 0.10 ms.

| Date in 2005 | Clips | Timing | One delay | Earlier window | Profile | Agreement |
|---|---:|---:|---:|---:|---:|---:|
| Jan 23 |78|42|27|36|15|63|
| Jan 26 |9|8|8|8|0|8|
| Feb 3 |47|36|30|32|17|39|
| Feb 7 |12|7|2|7|7|11|
| Feb 17 |16|12|10|14|8|12|
| Feb 18 |28|4|0|11|1|22|
| Total |190|109|77|103|48|155|

The primary score weights dates equally. Removing one date score
leaves +22.15 to +39.93 percentage points over timing. None of 199
within-date shuffles matched +33.27 points (95th percentile +7.25).
Shuffles can disrupt timing associations and shared audio. The earlier
window may contain other clicks and cannot exclude channel effects
specific to the focal click. Agreement on a delay alone cannot separate
reflections and overlapping callers, as in [T-615](../theories/failed/raw-ipi.md).

## Post-score checks

After seeing the primary gain we recorded additional checks at e62b42b90.
Removing each of nine dates from training and scoring and refitting
left +23.81 to +36.66 points on the remaining original test rows.
Every test label retained training examples. Weighting IDs equally
inside each date gave 38.91% versus 80.24%.

| IDN | Timing hits | Profile hits | Clips |
|---|---:|---:|---:|
|5560|6|41|66|
|5561|29|23|45|
|5703|46|48|49|
|5727|0|30|30|

Two IDs account for 65 additional hits while 5561 loses six. On Feb 7
the profile ties timing and misses five more than the single delay.
Another Codex agent independently implemented the matching of peaks
to predictions, binning, standardization and scoring on the same frozen
detections. All six hit counts and 155 agreements reproduced.
The next test needs independently localized calls on different receivers
with animals missing from the training catalogue and an abstention rule.

## Replay

Follow the linked T-1395 setup for Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues)
and Paradise et al. [S07](../SOURCES.md#s07-wham-clips), DSWP audio
CC BY 4.0, revision a2e5d6dd, mono WAVs 1–362. Use the same Python 3.8.1
environment with NumPy 1.18.4, SciPy 1.4.1 and scikit-learn 0.22.2.post1.
From this checkout, inspect the pinned T-1395 script before running.
It uses this tree's identical s07-join-audit helpers. Keep output local.

```sh
git fetch https://github.com/alitsvin/whales2human.git c9ee6374f7b2403bd139ad3f46ed9d5989c07e68
runner=$(mktemp experiments/replay1395.XXXXXX)
git show c9ee6374f7b2403bd139ad3f46ed9d5989c07e68:experiments/id_waveform.py > "$runner"
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_pulse.py ../inputs "$runner"
```

## Exploratory follow-ups after the primary report

Two agents recorded local plans after seeing the primary scores.
Replaying both checks reproduced the counts. Use the same command
above with id_pulse_checks.py in place of id_pulse.py.

**Specificity failed.** Shift the 30 bins within the same 441 samples.
Require the original window to beat both alternatives overall and after
each date removal with refitting. Mean accuracy was 50.87% at 0.1–3.1 ms,
72.12% at 2–5 ms and 72.49% at 5–8 ms. Original minus late ranged from
−2.79 to +7.95 points across nine refits. Early bins overlap the original.
Late bins have shorter overlap and could capture multiples of earlier
delays. These data do not isolate one physical mechanism.

**Agreement failed.** Keep timing and the full training model fixed.
Predict separately from odd and even matched clicks and issue their
common label only if they agree. Compare the same number per date of
full predictions ranked by maximum model probability, breaking ties by
lower clip number. Require higher equal-date precision even after each
date score deletion. Precision was 74.40% versus 73.77%, but dropping
Feb 17 changed the difference to −1.05 points. At 162/190 decisions
there were 39 errors versus 38. Both tests retain the closed gallery.
See #1407 for missing identities.

| Date | Early errors | Late errors | Agreements | Agreement errors | Ranked errors |
|---|---:|---:|---:|---:|---:|
| Jan 23 |35|17|67|13|13|
| Jan 26 |1|1|8|0|0|
| Feb 3 |22|21|38|15|13|
| Feb 7 |6|6|12|7|7|
| Feb 17 |9|6|11|4|5|
| Feb 18 |24|0|26|0|0|

## Stronger single-delay comparison after review

[Credit to @yesetsissenov](https://github.com/DenisSergeevitch/whales2human/pull/1399#issuecomment-7955268312)
for the nearest-median control, independent reproduction of our original
scores and the warning about click alignment ties. [Check](id_pulse_checks.py)
planned at d7eb7a250 after reading the results. Our original one-delay
control used a linear term. It understated what the strongest delay
alone could do. **The evidence does not justify a multi-delay advantage.**

Use each candidate's median strongest delay across training clips.
Compare absolute distance in 44.1 kHz samples, keeping half samples.
At 30 of 190 clips, two labels were exactly equally near. Accounting
for ties changes the conclusion. Here are correct counts and equal-date
accuracy. The second sample uses #1411's strictly earlier dates.

| Tie rule or model | All other dates (190) | Earlier only (103) |
|---|---:|---:|
| Lower ID first |146 (77.90%)|80 (75.91%)|
| Higher ID first |138 (69.38%)|72 (60.80%)|
| Half credit |142 (73.64%)|76 (68.36%)|
| Floating seconds, lower ID first |157 (81.80%)|80 (75.91%)|
| Timing plus delay profile |142 (72.12%)|71 (67.64%)|

We reproduced the review number by dividing by 44100 before taking
medians. Rounding then favors 5561 for 11 tied Feb 3 clips at sample
148, between medians 147 and 149. This explains how the number can
arise without claiming to know the reviewer's implementation. A second
calculation on cached peaks reproduced the discrepancy. Abstaining
on ties gives 127/160 correct and 72/95 with earlier dates only.
Taking the median of training-date medians gave 76.19% with ascending
ID ties. The most frequent training ID scored 37.86%.

| ID | Clips | Timing hits | Profile hits | Nearest hits, lower ID first | Ties |
|---|---:|---:|---:|---:|---:|
|5560|66|6|41|49|19|
|5561|45|29|23|23|11|
|5703|49|46|48|44|0|
|5727|30|0|30|30|0|

The profile got 64/111 on the two adults. Always predicting 5560 on
that post-selected subset gives 66. See #1414 for their direct comparison
and #1410 for why the nearest median still needs an outsider test.
Pulse spacing agrees with labels it helped assign. Only the frozen
alignment convention is tested here.

## Nonlinear timing models after review

@DenisSergeevitch reproduced the original and nearest-delay scores
and suggested stronger timing controls. We recorded the [post-score
plan](id-pulse-plan.md#post-score-nonlinear-timing-checks-after-review)
at 7c3d73680 after seeing the review. The [replay](id_pulse_nonlinear.py)
uses the same 190 clips, six folds and timing features. Each model
uses training-only standardization. Compare timing alone with timing
plus the 2–5 ms profile within each model. Counts are correct clips.
The fixed 5560 column uses no training data.

| Date in 2005 | Clips | Fixed 5560 | One neighbor | Forest 1 | Forest 2 | Forest 3 |
|---|---:|---:|---:|---:|---:|---:|
| Jan 23 |78|22|48 → 61|51 → 67|51 → 68|51 → 69|
| Jan 26 |9|0|1 → 5|2 → 2|2 → 2|2 → 2|
| Feb 3 |47|23|29 → 36|32 → 37|32 → 37|32 → 37|
| Feb 7 |12|9|7 → 7|9 → 11|8 → 12|9 → 12|
| Feb 17 |16|12|9 → 7|10 → 10|10 → 10|10 → 10|
| Feb 18 |28|0|27 → 25|26 → 28|26 → 28|26 → 28|

The final column drops one date score at a time without refitting.

| Model | Timing | With profile | Gain (pp) | Omit range (pp) |
|---|---:|---:|---:|---:|
| One nearest neighbor |57.56%|66.95%|+9.39|+2.38 to +13.77|
| Forest seed 1 |64.34%|73.50%|+9.16|+6.89 to +10.99|
| Forest seed 2 |62.95%|75.10%|+12.15|+7.92 to +14.58|
| Forest seed 3 |64.34%|75.32%|+10.98|+8.17 to +13.17|

The nearest-neighbor result agrees with the review. The reviewer's
forest timing range of 64.7–66.0% and gains of 7.1–11.5 points differ
from our replay. We used scikit-learn 0.22.2.post1 defaults except
300 trees, square-root feature sampling, one worker, no class weights
and seeds 1, 2 and 3. We did not tune to match the review. All models
reuse the same dates. The seeds do not supply independent evidence.

Use the same input directory and environment as above. The merged
#1395 script matches the pinned SHA-256. With that script in
experiments/ run

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_pulse_nonlinear.py ../inputs experiments/id_waveform.py
```

For a checkout predating the merge, pass the temporary #1395 runner
from the replay section as the last argument.
