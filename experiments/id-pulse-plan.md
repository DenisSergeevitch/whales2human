# Does a delay profile improve end-of-clip catalogue agreement?

@alitsvin with Codex. Exploratory reuse of #1395. We saw timings,
errors, spectral results and sample composition before this plan.
#71 and #1247 use other labels and #615 found repeatable but ambiguous
peaks. Predict forced S01 IDN at the end of one S07 mono clip.
No verified caller, listener or subsequent behavior is given.

Freeze #1395 at c9ee6374f. Require the same 231 available clips,
190 scored clips, four test IDs and six held dates or stop. Reuse its
matched clicks, exclusions, training-only scaling, balanced logistic
regression and rhythm baseline. Every view of a date stays together.
Use centered 441-sample windows starting 88 samples before each peak.
Divide absolute autocorrelation by full energy (zero for silence).
Average over matched clicks, then take maxima in 30 successive 0.1 ms
bins from 2 to 5 ms. Multiple peaks might preserve useful information
when the strongest peak is ambiguous.

Compare timing plus these 30 features with timing alone, timing plus
the single strongest delay (earliest sample on ties), and timing plus
the same profile measured 30 ms earlier as a channel control.
Report errors by date, odd/even peak agreement within 0.10 ms and
paired accuracy changes weighting dates equally. Require >5 percentage
points over timing, better than both other controls, positive gain over
timing dropping each date score, and above the 95th percentile of 199
within-date profile shuffles (seed 105). Otherwise retire this rule.
Shuffles may break rhythm associations. Echoes and acoustic annotation
can mimic identity. A positive result needs independent localization
and receiver transfer before use. Replay via experiments/id_pulse.py.

## Post-score sensitivity

After seeing 72.12% versus 38.84%, audit per-ID hits, equal weighting
of IDs within each date, and deletion of each available training date
with refitting. Keep the original test folds and rows, skip the held
date itself if deleted, and require every remaining target still has
training examples. Report the full range without changing the primary rule.

## Post-review nearest median check

[Reviewer @yesetsissenov](https://github.com/DenisSergeevitch/whales2human/pull/1399#issuecomment-7955268312)
reports 157 hits and 81.80% from the single strongest delay alone.
This result was known before our reproduction. For each of the same
190 trials take all training clips per label and choose the closest
median peak delay. Break ties by ascending ID. Also report ties,
the median of training-date medians, and the most frequent training
label. Show all labels separately. Repeat with strictly earlier dates
on the 103 eligible trials of #1411. No changes to original scoring.
If the nearest median matches or beats the profile, the added complexity
is unsupported. Use sample units throughout to avoid float tie drift.

Our first fit gave 146 hits and 30 exact ties. Diagnosing the discrepancy
on these same rows showed that changing units can reproduce the review
number. Report fractional credit, reverse ties, conversion to seconds
and abstention. Do not select tie direction by accuracy.

## Post-score nonlinear timing checks after review

@DenisSergeevitch reported that a constant 5560 nearly matches the
linear timing score and that nonlinear timing narrows the gain. We
saw the reported 57.56% nearest-neighbor and 64.7–66.0% forest timing
scores and gains of 9.4 and 7.1–11.5 points before this replay.
Keep all #1395 inputs, #1399 features, training sets, six held dates
and 190 cases. Report daily hits for constant 5560 and for each model
on timing alone and timing plus the original 2–5 ms profile. Fit
StandardScaler on training only. Use scikit-learn defaults except
KNeighborsClassifier(n_neighbors=1) and RandomForestClassifier with
300 trees, max_features="sqrt", n_jobs=1, no class weights and seeds
1, 2 and 3. Report every seed, paired mean daily accuracy gains and
ranges after deleting each date score. No retuning or change to the
original rule. These are exploratory checks of baseline strength.
