# Does calibration need the original click times?

T-2648 · @ivanbaluta · 29 December 2026 · exploratory paired measurement audit

[The score comparison, #4640](https://github.com/ivanbaluta/whales2human/blob/247fcd0d0e8c35b92c04d4815fdbb795b0b83b7f/experiments/score-pairs/README.md) found no consistent increase in switching for a trained projection versus squared length, but changed the score formula as well as the fit. We reuse exactly its 784 primary pairs. Keeping the projection and late marks fixed, the original calibration should prefer the listed rhythm more often than calibration on displaced early marks if the alignment of the early signal matters. A general direction of motion or regular background rhythm could work about as well without that alignment.

The [location scan](../click-imprint/locate-plan.md) also displaced evaluation times. The [lag scan](../click-imprint/lag-scan-plan.md) held templates fixed. Here **only the early times used for the fit move** in the main comparison. We know the [original result](../../discoveries/click-imprint.md), the [one-mark audit](https://github.com/ivanbaluta/whales2human/blob/77e3d09c7a0b401d383be208dceeb7d285a6a3b4/experiments/trained-shift/README.md), [#4268](../matched-search-rhythm/plan.md), [#4282](../within-sample/README.md) and the [other-wearer comparison](https://github.com/ivanbaluta/whales2human/blob/e687c56bdfbdd0a53b6b17712c6b5ced4b529ec3/experiments/rhythm-transfer/plan.md). No new displaced training scores inspected. All [encounters](../../SOURCES.md#which-recordings-overlap) are reused, including other devices and annotations. This is offline after both windows and their controls. No per-click attribution, behavior forecast, inference about hearing, independent population or progress change.

## Inputs and dates

Use Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3, one BLAS thread. Follow [order.inputs and record](../click-imprint/order.py) and their original pins. [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt via Marques and field teams f35af43, [S06](../../SOURCES.md#s06-depth-and-posture) Jacobs et al. v2 A, M and fs with sample zero at tag second zero, [S1821W](../../SOURCES.md#s1821w-wear-estimates) wear and [bout labels](../behaviour-labels/README.md) by @yesetsissenov. Check deployments.csv and bouts.csv with LF line endings, the latter against bouts.sha256. Native axes and times. No depth correction. All prh10 at 10 Hz except 134a, S429C sw16_134ad and prh13 at 12.5 Hz.

| Date | Tag, inclusive wear seconds, wearer ID |
| --- | --- |
| 2014-04-16 | 106a 9925-30598 5720, 106b 0-32117 5719 |
| 2014-04-24 | 114a 3050-27988 5979, 114b 0-23339 5987 |
| 2015-03-26 | 085a 0-34153 5151 |
| 2015-04-07 | 097a 0-23060 5759 |
| 2015-04-10 | 100a 0-20510 5981, 100b 0-33917 5979 (parent and broad audit only) |
| 2016-04-12 | 103a 0-22118 unknown |
| 2016-04-24 | 115b 0-2908 5712 |
| 2016-05-12 | 133a 0-22222 5987 |
| 2016-05-13 | 134a 0-13194 5981 |

Verify identities independently of sensor scores with Assayag, Gero, Paradise and Diamant [S19A](../../SOURCES.md#s19a-retagged-deployment) aab40e2, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Tag swDDDx, one nonempty Name and exactly the listed IDN after dropping 0 and 9999, except 103a with UNID and no usable ID. The two 10 April wearers are 5981 and 5979. Exclude both IDs on every date and 103a from the **other wearers** comparison. Combine both tags of 5987. Separately restrict to the four other wearers with [T-2858 NAMED agreement](../tag-names/names.txt) on those deployments, 106a, 085a, 097a and 133a.

## Original training and checks

Use binary64 and the [original code](../click-imprint/order.py). Split each full sorted unique sss list at gaps outside [0.25, 1.5] s. Take nonoverlapping 48-mark blocks starting with the first in each stretch. Discard tails, then blocks outside [on+48, off-48]. For mid = (on+off)/2, use only blocks ending strictly before mid-60 for training and only blocks starting strictly after mid+60 for evaluation. Discard the rest. Require at least 20 early and 20 late blocks per tag, else abstain for that tag. Retain all early training blocks under that rule regardless of position labels.

Fit each tag and each sensor separately, A for acceleration and M for magnetic comparison. Use [score.vector and template](../click-imprint/score.py). Take second differences on each axis. With i = floor(fs*t) and f = fs*t - i, interpolate (1-f)d[i+j-1] + f*d[i+j] for j = -2 through 2. Normalize each 15-vector to unit length, leaving zeros. Average over 48 marks. Per early block subtract the mean of the vectors for the same block at -17 and +17 s from the actual block vector to obtain x. Add 0.1 times trace(C)/15 to each diagonal of population covariance C of x. Solve the regularized system against mean x and normalize the weights to unit variance under the regularized matrix. Freeze for both starts and all controls. Stop for bad pins, rates or IDs, singular calibration, missing or nonfinite sensor samples.

For original X and reversed R take the dot product of each block vector with the weights. Give X one point if strictly higher, half on an exact tie, else zero. Reverse the gaps keeping endpoints by reflecting each interior time around their midpoint. Repeat at -17 and +17 seconds, shifting **both** X and R. These are separate background comparisons. No requirement to beat the two shifts in a single window. Average within tag, then equally over eligible tags on a date, then equally over dates.

Require the published 2,445 late blocks on nine dates and pooled credits at 0, -17, +17 s of A [1610,1193,1232] and M [1431,1246,1209]. Equal-date means must agree within 1e-8 with A [0.65258311,0.49369676,0.50335085] and M [0.63505153,0.52291161,0.49303170]. Stop on disagreement.

## Match the opportunities

Use the [#4639 selection](https://github.com/ivanbaluta/whales2human/blob/77e3d09c7a0b401d383be208dceeb7d285a6a3b4/experiments/trained-shift/plan.md) unchanged.

- Broad audit - all nine dates. Append the immediate next mark on the full list to each original late block only if the gap is within [0.25, 1.5] s and that mark <= off-48. No position filter. Adjacent pairs can share a mark. Match on full tag and one-based starting rank, once per pair. Verify padded early and late ranges (17.4 s on each side) are disjoint on each tag, and each trained first vote against the parent on both sensors and all shifts.
- Primary - among those pairs exclude both 10 April tags. Keep only ranks that start a maximal regular stretch (first mark of the list or preceding gap outside [0.25, 1.5] s). No sliding to become eligible. Require tag_position=ok throughout [first-17.4, mark49+17.4] s inclusive. Bouts are half-open [start_s,end_s), adjacent clear bouts allowed. Also repeat without this position screen. The 115b positions are all unknown. Require 2,426 broad, 940 outside April 10 at stretch starts before the screen, 784 primary and 545 primary on the other wearers.
- Compare the first 48 with the last 48 of each 49-mark pair. For separate reversals R use each window's own reversed gaps as above. For the common reversal F reverse all 49 once, taking the last 48 reflected times for start 1 and the first 48 for start 2. Require the #4639 zero-calibration primary A win counts of 506 and 509 under R, 191 R and 79 F strict switches. Also require 515 R and 220 F switches in the broad audit. Stop on any mismatch.

## Three fits, one late test

1. Keep the early membership, rank order, sensor records and number of blocks identical in all fits. Per sensor and tag separately, add delta = 0, -30, +30 seconds to **every** early mark before forming its vector and the two displaced vectors at delta-17 and delta+17. Recompute the means, covariance, regularization and weights for each fit exactly as above. Never refit on the late blocks, average weights, reverse a sign or select a shift from the results.
2. Moving by 17 s would put each original time into the subtracted background. The two 30 s controls use offsets -47, -30, -13 and +13, +30, +47 s, disjoint from each mark's own original time. Thirty seconds is an integral sample count at both rates. Verify early coverage with 47.4 s padding and strict separation from late intervals padded by 17.4 s. No wrapping, interpolation across boundaries, clipping or reselecting stretches. Check how often each displaced **center** is within one native sample (absolute seconds <= 1/fs, binary64) of any mark in the full unique list. Pool counts over all early marks from the twelve tags separately per direction. These possible coincidences are descriptive only. Other clicks and background motion may still be present.
3. Score X (listed), R and F with each template on **exactly the same late times**. Use both starts with equal weight. For each score contrast average the two control credits after making the decisions. Count zero vs each offset separately (zero alone wins, control alone wins, both, neither, ties). A switch is a strict 0 to 1 or 1 to 0 change between starts under one fit. Report both directions, including counterexamples. Show the first case with zero beating both controls and the first with both beating zero on start 1 in table and list order if available.
4. Also evaluate the *same* late pairs with both alternatives shifted together by -17 and +17 s as a background check, averaging these two sets of credits. Report the lead at listed times minus the lead on this background. Repeat with M, with F and with the wear and broad selections. No comparison to a shifted series is a claim of silence or a true negative.

## Decision before scoring

Primary is A versus R at the listed late times. Compute each pair's mean credit across starts under zero, minus the mean across the two control fits and starts. Report percentage points. Average pairs within tag then equally over eligible tags in each group, then groups equally. Group by date and separately by the other wearer IDs above. Empty groups abstain. Require >=5 dates and >=4 other wearers, a strictly positive lead on a strict majority of each, and mean lead >=5 points overall and after each single omission in **both** groupings. Five points is the practical margin from the [parent order test](../click-imprint/order-plan.md), now applied to changing the fit. Also require zero to beat each individual displaced fit on average in both groupings. Failure leaves the prediction unsupported or the sample insufficient. The two groupings overlap.

Report each group, omission ranges and fraction of all group sign assignments reaching the observed mean (1e-12 slack in fractions, an exchangeability check only). Join 12 and 13 May 2016 as one date and check the four photo agreements separately. Show how often choices change after moving the start, without a directional prediction. A similar calibration advantage on M weakens an acceleration-specific interpretation. A comparable advantage on displaced late marks weakens the case for alignment to the listed timing. No diagnostic can rescue a miss.

Run `python3 -I experiments/training-time/compare.py "$D"`. Independently reconstruct the original inputs, selection, fits, votes and contrasts. Record contrary results and changes. No source rows or recordings included. No contact or playback.
