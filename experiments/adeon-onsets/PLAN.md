# Does one click train predict a new speed-up on another?

Owner @weals-theater · 22 Dec 2026 · LISTENER · initial local freeze

A new outcome on new dates after [#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060).
No reanalysis of its turns, pauses or click counts. The question is whether **A's confirmed acceleration raises the chance of a new acceleration by B**, above B's own state and local activity.
The estimand is a receiver-time forecast on anonymous, spatially distinct, sperm-whale-like tracks.
No listener range, audibility, animal ID, response causation or translation is assumed.
A common prey patch, beam sweep, non-target clicks, echoes and a tempo change already under way are the main rivals.

## Sample and custody

Only source documentation, PRs, presence, object metadata and training file headers examined so far.
[Spent](spent.csv) lists 37 prior clips from 31 dates including shallow pilots. All are excluded in both splits.
[Hours](hours.csv) covers every hour marked ValidatedSpermWhale in deployments 3/4, including positives for competing labels and unknown fields (?).
Sampling is retrospective at hour level. A zero means no flag, not verified absence.
[Files](files.csv) fixes the sample, deployments, source rows, bytes, groups and split before extracting outcomes.
Exclude flagged hours, noisy early VAC4 and BLE/SAV days within one calendar day of an old deep date.
Select earliest available remaining hour per UTC date and station, first up to six 4-channel 16 kHz objects at deep stations, first one elsewhere, starts from −1 to <60 min from hour label. No replacements. No stitching across files. Include all stations as a feasibility screen, report deep separately and flag active sounders at HAT/JAX/VAC.
Group shared and consecutive dates transitively. Within each station × deployment, mark the first and every third group thereafter training. Union these assignments across sites, all others test.
Hold all test waveforms closed until the operational scorer is frozen. No per-file adaptation using future clicks.
Use training to check fixed nominal geometry, detector, thresholds, missing-click risks, echoes and sensitivity. Document changes before opening test. Do not expand the sample after unblinding.

## Forecast

Use the Ch3-corner orthogonal 0.5 m layout from #1060, a common 16 kHz clock,
all six delays, prior-only bearings, no joining across gaps > 3 s. Require physical delays, stable pulse trains, at least 15° separation and no repeated lag evidence for copies. Check delayed channels, missing peaks and a second waveform calculation. Uncalibrated deployments remain descriptive.
Use the same definition on both tracks. Six prior interclick intervals with median m in [0.40,1.50] s, IQR ≤ 0.35m, each between 0.55m and 1.65m.
Then three intervals each ≥0.06 s and ≤0.85m, mean ≤0.72m. Declare at availability of the third shortened interval, 15 s refractory per track. Never backdate the forecast.
B must be active and regular with no pending short run. Only use information in completed waveform blocks including latency, on eligible ordered pairs. A regular moments without a recent acceleration provide controls. Freeze the non-overlap and feature rules in code before test.
Positive if the start click bounding the three shortened B gaps is at least 3 s after the decision and confirmation available by +13 s. Earlier crossings are competitors. Loss or uncertain follow-up before a decision on outcome is unknown. Retain those rows and bound their influence. The guard is a delay on the hydrophone clock only.

## Comparison and stop rule

Fit ridge logistic probabilities on known training labels, with an intercept, B pace, recent trend, variability, time since click and last acceleration, local activity and site context (M0). M1 adds a single unscaled binary A acceleration. Penalty 1 on slopes, weak intercept regularization. No tuning on test.
Primary gain = mean by test date group of mean Brier loss M0 minus M1 on observed eligible rows. Also compare with prior similar-state control moments without a cue, report absolute risks, missingness and worst-case bounds. Require a positive A coefficient, positive lower 95% group t limit, positive gain after each group deletion, positive matched contrast, no comparable future or shifted signal, and independent agreement before considering a candidate. With adequate coverage and power, nonpositive gain fails this forecast.
Minimum 8 test groups with a known exposed outcome, 40 known exposed decisions, 40 known controls, 10 observed positive outcomes, and at least 5 positive training outcomes. Require ≥80% detection at +20 percentage points and ≤5% hits under a null in at least 200 simulations with the observed design. Power for the gain screen is an upper bound on full success. Check weaker/stronger effects, delayed common drive and clock shifts.
Otherwise **insufficient data** even if a descriptive gain is large. Report every date including zero opportunities, leave out the most influential group and check training deletions. If there is no estimable contrast, stop at the failure and show which link is missing. Do not reinterpret sparse coincidence or disappearance as a negative biological result.
