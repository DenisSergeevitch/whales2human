# Which of two recent reference tracks made the next click?

Exploratory Stage 1 after #1060 and #1435. Their pair and tracking
results are known. No new dates. The question is whether adding spectrum
to timing and level improves a two-track decision on an unseen site,
given correct reference history. This does not test recognition across
encounters. No prediction of animal behavior or listener inference.

## Sample and pairing

Use all 26 #1435 evaluation FLACs, unmodified #1060 calibration by
recorder and #1435 direct-path SW classification and channel-one features.
Rebuild all_sw in chronological order. Retain all tracks and clicks,
including outside the overlap mask. Unlike #1435, no angle, multipath,
regularity or overlap cuts on pairs. Otherwise membership could depend
on the target label. Four channels, future observations and signal
features help select the supplied tracks. They are provisional references.
The mono decision is conditional on preselection and oracle history.

At each click j take the last two distinct reference IDs strictly
before j in all_sw order, most recent first. Require two previous
clicks from each. All four ages must lie in [0.05,2.50] seconds.
No replacement candidates. Only now read the target ID. Keep targets
matching either candidate for the primary forced choice. Count neither
separately. Report every date. Require at least 20 queries of each answer
position per date, at least six dates and at least two per site.

## Prediction and checks

Train on qualifying BLE dates to test SAV and conversely. Use only
eligible closed queries for training. Give each of the four pairs
target 1 if it links the current click to its true track and 0 otherwise.
Use #1435 equal-date/class weights, training-only scaling, L2 logistic
fit and exact temporal features on the full SW timestamp stream.
Compare timing T, amplitude A, T+A, and T+A plus the five spectral
distances S. No IPI, bearings, track names, station or truth-derived
regularity as inputs. Average the two probabilities per candidate.
Higher wins, ties half. Measure accuracy equally over answer positions
then over dates. Require TAS gain over TA >2 points, positive on both
sites and after dropping each date score. Show omission of May 1 2019
given its proximity to April 30. Report nearest-in-time, latest pair
alone, and swapping the two candidate spectral blocks at test time,
preserving recency order within blocks. Require gain over the swapped
control. Repeat with greedy disjoint sets of five clicks within dates,
reporting support. Shared track labels and two sites limit inference.

For a separate rejection diagnostic, issue only if the largest TAS
mean is >=0.80 and the other <=0.20. Show named, wrong and withheld for
closed and neither cases. No threshold selection. A successful closed
choice cannot validate a missing-source decision.

## Rollout check after the one-step result

The 91.80% closed score assumes clean prior histories. Freeze both
site fits and test the next five marks starting at the first qualifying
query. Fix the two original candidates. Select every such block greedily
without reusing any mark (the earliest seed must follow the last reserved
target). Require five marks left in the file. Do not select on future
outcomes. Include neither cases and every position even if a history
goes stale. Keep the same comparison features using the current two
most recent marks per candidate, full observed timestamps up to the
target, and the same age bounds on all four. An out-of-bounds history
causes abstention. Score the full model with oracle updates (append the
actual mark only for a candidate, even after abstention), forced self
updates and gated self updates (original .80/.20). Also use forced TA.
For self updates append only issued marks, even mistakes. A forced tie
abstains. Report hits out of all closed cases, accuracy among issued,
neither cases assigned, wholly correct blocks, by position and site.
Also report five closed marks throughout as an explicitly selected
sensitivity. These are short seeded rollouts with reference detections,
not autonomous tracking. No model selection or revision to the primary.

## Learn a neither decision after the feedback check

Can direct three-way training recover more closed targets at >=95%
precision across all assignments? Freeze the same cache, split, histories
and qualifying dates. For each candidate take the mean and absolute
difference of its two 20-column comparisons. Stack most recent candidate
first. Train one linear three-way softmax with intercepts, unit L2 on
slopes, unweighted training standardization, equal date weights summing
to training query count, no class balancing. Include neither directly.
Issue the highest candidate only at >=0.95 of the three-way distribution.
Otherwise abstain. No threshold sweep. Compare the #1570 high/low gate,
and rank by the higher of the two candidate probabilities to match the
gate's count within each date. Break ties by time. As a basic ranking
control use the gap between #1570 mean scores at those same counts.

Require at least five percentage points more correct coverage of closed
queries, >=95% precision including neither errors and <=2% false issues
among neither queries on each held site. Check disjoint histories and
omit each date score. Show performance under equal issued counts. This
is a post-score experiment on known reference data. No claim about
autonomous tracking or portable calibration.

## Three-way feedback after scoring direct classification

Add the same frozen .95 rule to the existing five-step blocks, including
the stale-history rule. Compare with gated TAS. Count coverage, all
issued precision and neither errors separately by site. No refit on
the target site. Keep earlier results even if they conflict.

## Replication on the remaining #1152 BLE files

After all prior results, freeze the SAV-trained models from #1570.
Check all 36 BLE clips in #1152 files.csv (12 other dates, both of
their splits). We saw the #1152 day table on acceleration. No new
retrieval scores yet. Use all three files per date, restart histories
at file boundaries and calibrate #1060 geometry separately by deployment
from only these 36 files. No retraining or evaluation-date scaling.
Use the same 20-per-answer date floor across the three files together,
report all dates, require >=4 qualified dates and both recorders.
Reapply the two-point TAS vs TA criterion with positive gain excluding
each date and on both recorders. Report disjoint results and the swap.
Reapply the direct .95 rejection test vs the .80/.20 gate, pooled across
qualified dates. Require >=95% precision, <=2% false issues among neither,
and five points more correct coverage. Report omissions and separate
recorders. Repeat the original five-step feedback check. Do not select
another cutoff. These dates share BLE instruments with the prior test,
not the SAV fit. Source labels remain inferred.
