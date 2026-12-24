# Does removing broad spectral shape help distinguish the two adults?

Exploratory after #1399 and #1414. #812 and other S120 studies use
cepstral peaks. Here compare signed real cepstrum profiles with waveform
autocorrelation on the S07 adult problem. The log spectrum turns a
multiplicative response into an additive term. Excluding low quefrencies
may attenuate smooth coloration. Echoes and narrow filters may remain.

Use the frozen #1414 protocol, 5560 vs 5561, **1+1+3 only** both sides.
At clip end guess S01 IDN. Neither label nor anchors are independent
localizations. Three shared dates, balance ID cells within date, hold
out a date, fit exactly as #1414. Report per-ID errors, equal-date
balanced accuracy, each omitted score and dates with >=3 of each ID.
Also report all types on those dates as sensitivity.

Reproduce #1399 windows, lags, bins and averaging. For each 441 samples
subtract mean, use rectangular window, 1024-point real FFT, log magnitude
floored at 1e-6 times its maximum. For zero energy return zeros. Inverse
real FFT at length 1024, retain signed coefficients at #1399 lags.
Average across anchors then take maximum in each bin. Repeat at #1399
early positions. Compare rhythm R, R plus original profile A, R plus
early cepstrum E and R plus cepstrum C. Require C >=60% balanced,
over five percentage points above both R and A and higher than E.
Require positive C minus A after each score omission. No tuning.
No inference about listeners, age, or physical source. Failure retires
this representation on this adult task.

## Additional checks after the primary result

We saw C at 82.05% for 1+1+3 and 70.58% overall. On 1+1+3 compare
the cepstrum alone, rhythm plus cepstrum with both window ends moved
0.5 ms each way, and rhythm plus a 30 ms later control. Repeat the
original four-way comparison excluding every primary clip sharing a
nonconstant exact 1102-sample aligned block with another primary clip
(search all offsets on the second clip). Report lost cells. These
checks cannot turn reused dates into an independent replication.

## Matched deletion diagnostic after the reduced result

Take 999 random subsets matching the exact six retained cell counts
without replacement within each draw. Refit all folds. Compare observed
reduced C minus R and C minus A with these distributions using inclusive
lower tails. Report quantiles and frequency of losing either advantage.
The draws can contain shared audio. They measure thinning sensitivity,
not a randomized intervention or an independent significance test.

## Missing-name check after the same-type result

Without changing the #1538 rule or any fold, replace only the 30 profile
bins with aligned cepstrum, retaining its original single lag and rhythm.
Apply to all types. Require the same joint thresholds and report the same
chronological and 2007 controls separately. No new threshold or selection.

## Agreement after seeing both separate results

Issue a name only if the two frozen #1538 versions independently issue
that same name. Require the original gates on the masked and earlier-only
trials separately and at most one error on the 13 outsiders. No tuning.

## Conditional rejection on a third recording setup

After the agreement results, freeze both verifiers and their intersection.
Score the #914 join of the 218 sw061b March stereo clips. #1508 examined
detection on this material. The catalogue check is new. IDN 5586 is
absent from the 231-clip 2005 library. Do not equate tag and caller.
Use only complete 5–10 click rows with that explicit IDN and Focal=1.
Report IDN=0 separately as unscored proposals. Do not transfer caller
labels to them.

Resample 120 kHz to 44.1 kHz by 147/400. Take maximum absolute sample
within 88 samples of each projected mark (0.5 s leading margin), remove
marks within 10 ms inclusive of another row on the #914 clock, omit
clipped windows (absolute magnitude >=0.999 of full scale within the
original 10 ms analysis window on native audio). Require >=4 marks.
Rebuild gap, lag and profile features from those anchors. First channel
primary, second separately. Group by connected crop time intervals
with 0.5 s margins on the tag clock across all 218. Also use #914
30 s activity clusters. Report proposed names, equal component means
and leave-cluster-out range. Require at least 30 eligible IDN 5586
clips and three clusters, <=10% agreement assignments by clip and
component on each channel and after each cluster omission by clip.
These constraints test catalogue consistency on one new setup only.
No known positives. Rejecting everything would pass here.
