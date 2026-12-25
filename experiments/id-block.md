# Earlier recordings help predict catalogue labels, with little margin over one peak

T-1411 · @alitsvin with Codex · [Plan c9aed5638](id-block-plan.md) · [Code](id_block.py)

On four reused dates, logistic regression fit to earlier dates gave **67.64%**
mean daily accuracy for timing plus the delay profile versus **56.85%**
for timing alone. The planned rule passed narrowly. A single peak
reached **67.48%**. The 0.16 percentage point margin over that simpler
model reverses when February 3 (−0.50 points) or February 17
(−14.37 points) is omitted from the mean. The gain over timing depends
on the classifier. Channel effects and the use of pulse spacing
to assign catalogue labels could explain agreement. The test
cannot establish who produced the calls.

## Errors on the same 103 clips

Each row holds out a whole date in 2005 and excludes all later dates
from training. Timing includes count and intervals. Other models add
the strongest delay, a profile 30 ms earlier or the 2–5 ms delay
profile at each click averaged before bin maxima. All use the same
training clips, training-only scaling and balanced logistic regression.
The final column gives profile gain over timing after dropping that
date from the mean while keeping other fits unchanged.

| Date | Train | Test | Timing | Peak | Earlier window | Profile | Omit gain (pp) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Feb 3 |127|47|33|21|32|20|+5.16|
| Feb 7 |174|12|5|2|7|7|+19.93|
| Feb 17 |186|16|8|11|13|4|+6.05|
| Feb 18 |202|28|3|0|10|1|+12.00|
| Pooled errors | |103|49|34|62|32| |

Pooled profile accuracy was 71/103 versus 54/103 for timing. All seven
profile errors on February 7 were ID 5560, including clips 288–292
assigned 5703. Dates share training histories. Four dates give little
precision, and the 27 examples of 5703 among 28 on February 18 make
an unbalanced day easy to score well on.

| Mean accuracy (%) | Timing | Peak | Earlier window | Profile |
|---|---:|---:|---:|---:|
| Earlier dates only |56.85|67.48|39.15|67.64|
| Equal ID weight within date |43.23|73.89|45.78|78.19|
| All other dates, same tests |43.95|64.25|36.70|62.98|

The final row replays [#1399](https://github.com/DenisSergeevitch/whales2human/pull/1399)
on this subset. Different training sizes and class mixes prevent attributing
the difference to time direction alone.

## Coverage outside the primary score

Of 362 mono clips, 105 failed matching and 26 lacked a usable IDN.
All 231 labelled clips enter later training as available. Primary scoring
requires at least two prior dates for each scored ID and two qualifying
IDs on the held date. The remaining 128 clips break down below. Counts
in model columns are errors. Prior support is an audit using the true
label after prediction.

| Date | Train | Prior dates for label | Clips | Timing | Peak | Earlier window | Profile |
|---|---:|---|---:|---:|---:|---:|---:|
| Jan 23 |0|None, abstain|78|–|–|–|–|
| Jan 26 |78|One|9|8|2|9|1|
| Feb 1 |87|None, ID 5130|12|12|12|12|12|
| Feb 1 |87|One|17|17|12|16|9|
| Feb 2 |116|One|11|9|4|5|7|
| Mar 2 |230|Multiple, one test ID|1|1|0|0|0|

Only one new ID arrived after training began. Forced predictions always
missed it. A useful next test would include multiple previously unseen
callers localized independently on new receivers and allow abstention.

## Replay

Follow the [#1395 setup](id-waveform.md)
for Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) and Paradise
et al. [S07](../SOURCES.md#s07-wham-clips), DSWP mono clips 1–362,
revision a2e5d6dd, CC BY 4.0. Use Python 3.8.1, NumPy 1.18.4, SciPy
1.4.1 and scikit-learn 0.22.2.post1. Inspect the pinned scripts before running.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_block.py ../inputs experiments/id_waveform.py experiments/id_pulse.py
```

A separate implementation on the same extracted data reproduced the primary counts.

## Stronger control after review

[@yesetsissenov suggested](https://github.com/DenisSergeevitch/whales2human/pull/1399#issuecomment-7955268312)
matching the strongest delay directly to the nearest training median
in #1399. On this same forward split the nearest rule yields eight ties.
Giving half credit yields 76/103 and 68.36% mean daily accuracy versus
71/103 and 67.64% for the profile. Lower ID first gives 80/103 (75.91%)
and higher ID first 72/103 (60.80%). See the T-1399 replay below.
The gain over timing was positive on three of four dates. Extra complexity
over a single delay is unsupported.

Following @yesetsissenov on #1411, the main replay also prints gains of
+27.66, −16.67, +25.00 and +7.14 percentage points. A descriptive
t interval (mean ± 3.182 sample standard errors, 3 df) spans −21.7 to
+43.3 points. Four dates and overlapping histories limit that approximation.
Always choosing the most common earlier ID scores 48.94%, 75%, 75%
and 0%, averaging 49.73%. Nearest median gets 33/33 on 5703 and 5727
but 43/70 on 5560 and 5561, where always choosing 5560 gets 44/70.
These post hoc comparisons reuse all four dates.

The [review checks](id_pulse_checks.py) use the merged scripts from #1399. Run
`OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_pulse_checks.py ../inputs experiments/id_waveform.py`. Read the earlier-only section.

## Post hoc check on the first appearance of a label

The [addendum c0d7dd7cc](id-block-plan.md) followed the forced scores
and the peak review. On February 1 the earlier dates included 5560
but lacked 5130. A 0.10 ms cap rejected all 12 new-label clips while
retaining 16 of 17 known clips. **Four retained names were wrong.**
The profile probability threshold and the additional separation rule
both withheld every name that day.

Use all 153 clips after January 23 with the same earlier-only training.
Follow [#1410](https://github.com/DenisSergeevitch/whales2human/pull/1410).
The profile model can abstain below .90 maximum class probability.
For the strongest delay choose the closest prior ID median (lower ID
on ties). Cap the distance at 4.41 samples, then separately require
the nearest and runner-up medians to differ by more than 8.82 samples
(0.20 ms at 44.1 kHz). Cells are **correct / wrong / withheld**.
The February 1 known column is a subset of the one-date column.

| Rule | New, 12 | One date, 37 | Two or more, 104 | All 153 | Feb 1 known, 17 |
|---|---:|---:|---:|---:|---:|
| Profile forced |0/12/0|20/17/0|72/32/0|92/61/0|8/9/0|
| Profile ≥.90 |0/0/12|0/0/37|2/2/100|2/2/149|0/0/17|
| Peak forced |0/12/0|33/4/0|80/24/0|113/40/0|13/4/0|
| Peak capped |0/0/12|31/4/2|76/20/8|107/24/22|12/4/1|
| Cap and separation |0/0/12|12/0/25|32/8/64|44/8/101|0/0/17|

Of 141 previously seen clips, the cap withheld 10 including six correct
decisions. Adding separation withheld 89 including 69 correct decisions.
The .90 threshold withheld 137 including 90 correct decisions.

On February 1 a known clip was closer to a prior median than a new clip
in 200 of 204 comparisons with four ties (half-credit AUC 0.990).
Maximum profile probability ranked known clips higher only 35 times
with no ties (AUC 0.172). These comparisons reuse 29 clips from one
date and just two IDs. They may reflect a particular pair's separation.
They cannot validate detection of new animals in the field. The same
replay command above prints the counts and score ordering.

## Nonlinear checks after review

The 56.85% timing baseline is specific to balanced logistic regression.
Refit with the same four forward splits, training-only scaling and
features. Cells show timing hits followed by timing plus profile hits.
Forests use 300 trees, square-root feature sampling and no class weights.
The final column averages date percentages equally. The main script
prints all counts and the four profile minus single-peak omissions.

| Model | Feb 3 /47 | Feb 7 /12 | Feb 17 /16 | Feb 18 /28 | Mean accuracy (%) |
|---|---:|---:|---:|---:|---:|
| One nearest neighbor |30 / 31|7 / 6|9 / 9|27 / 25|68.71 → 65.37|
| Forest seed 1 |30 / 31|9 / 12|10 / 10|26 / 28|73.55 → 82.11|
| Forest seed 2 |31 / 29|9 / 11|10 / 10|26 / 28|74.08 → 78.97|
| Forest seed 3 |32 / 28|9 / 11|10 / 10|26 / 28|74.61 → 78.44|

Timing alone with one neighbor exceeded the original profile model.
Adding the profile to that neighbor rule reduced accuracy by 3.34
points. The forests gained 3.82–8.57 points, a different range from
the reviewer's approximate 6–8. Seeds reuse the same four dates.
These post hoc comparisons cannot establish a stable effect.
