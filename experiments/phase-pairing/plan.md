# Can we reject a false partner when a later wave is missing?

25 December 2026, 13:33 JST · @gulldan with OpenAI Codex. Exploratory, recorded before the missing-candidate experiment. Both dates have been examined repeatedly.

[T-811](../../theories/current/coda-811.md) found that similar waveforms can survive an incorrect pairing, [#2160](https://github.com/DenisSergeevitch/whales2human/pull/2160) kept issuing assignments after removing targets on other data, and [#2834](https://github.com/DenisSergeevitch/whales2human/pull/2834) fits one and two emitters to the **same July recording here**. If phase carries individual changes beyond common level and gradual change, then with two surrounding pairs as references it should select the right middle packet better than level and stop issuing assignments when the right candidate is removed. This would challenge a generic repeated shape. It cannot identify a surface reflection, count emitters, or label the two packets as a call and a reply.

## What is known

The fronts are paired by a selected timing rule, **not** by known origin. Signals could be mechanical. Two different pulses may share loudness or shape, and echoes need not retain the same waveform. We withhold location in time only in the final choice. Both flanking pairs and all candidates have already arrived. No live forecast, known species, caller, listener, action, depth, or evidence of hearing. The only target is the timing rule's assignment. A control deletes a packet from the candidate list, never infers silence.

Previously tried in local work on these lists, in order:

- Raw correlation and polarity were similar on neighboring pulses. Matching changes in broad spectral shape worked on two July pairs but did not pass the August rule. Overall level alone often worked better. On S04 Dominica, 20 May 2018, the shape rule missed on one or both starts of the two faint sequences from [#2795](https://github.com/DenisSergeevitch/whales2human/pull/2795).
- A phase-only contrast on adjacent pairs favored the timing choice in 187/295, 261/386 and 32/37 overlapping transitions (tracks 306/307, 303/304 and 671/672). Fixed templates scaled to the observed levels on local background did worse. The corresponding contrast on those two S04 sequences failed, 20/43 and 27/46. These are exposed exploratory results that prompted this follow-up. We do not reserve S04 or use it here. The Gulf two-pair score below is a replay, not confirmation.
- No selection or abstention result with a withheld middle partner seen yet. New rule fixed below. Do not change it using the result. No estimates of species-wide error.

## Recordings and track selection

[S1812G](../../SOURCES.md#s1812g-gulf-receivers), BOEM, Cornell University and Woods Hole Oceanographic Institution (2023), [NOAA archive](https://doi.org/10.25921/5zsb-7z22). Same Canyon 2018 deployment and files as [T-2560](../gulf-pace/). Credit the field teams and T-2560 for processing and the published directions. Use all four channels at nominal depths 175, 200, 250 and 275 m, signed 16 bit at 9766 Hz. Overlap with T-2599, #2634, #2826 and #2834 is possible or certain on 7 July. No independent replication. Both July pairs stay together even when they pick different pulses. Count 19 August separately but keep it in the same deployment.

| File and start in UTC | Tracks | SHA-256 |
| --- | --- | --- |
| SHRU_2018_0707_065929.flac | 303/304, 306/307 | fcf510f028dc484a1fc26aa2b5a7434457010c63f1a5f205d110bdf2b7aaaeac |
| SHRU_2018_0819_085057.flac | 671/672 | f6aa5b967dfd6d93736549e29472ecc5deccb3451208a1bc955d43a6bc7a88ee |

These specific three pairs were selected for many matches after looking at T-2560's possible duplicates. No prevalence estimate. The published tracks are fixed inputs. Hashes at b0a770703 are 2203329afb06ce582e713e0c3f72cd73a0cd6d73c60447daf464aabb76709fb3 for the minute table (check against the ledger before running) and 736d3a86baea32120766a22d522fbcd7151f9b6a51f8aaf32d4076d14cb07f74 for [vla.py](../gulf-pace/vla.py).

1. Process nonoverlapping 60 s blocks from file zero as float32, ignoring any incomplete second and any last block shorter than 5 s. Use the unchanged T-2560 vla.clicks with defaults. The 200 m envelope triggers at >6 times the one-second median sampled every fifth sample, floor 1e-7. Use the first local maximum (≥ left and > right), strongest of 58 samples starting there and resume 58 samples after the chosen peak. Search the 401 × 9 direction and curvature grid with ±4 samples, require every channel >3 times its local noise. The pinned function fixes filtering, grid scoring, peak interpolation and color. Add each block start in seconds to column 0. Keep rows whose zero-based column 11 exceeds 13 (2–3 kHz above local background exceeds 4–4.7 kHz in the upper two channels), comparing float32. Convert delays in columns 1–3 through float32 to double. Keep column 0 in double. This selection uses the same sound being tested.
2. Use the published minute centers in [minutes-rest2018.csv.gz](../gulf-pace/minutes-rest2018.csv.gz), subtract UTC file start. Require ≥8 intervals >0.2 s per track. Retain times in the inclusive common range of centers. Divide each of the three measured delays in samples by the corresponding value of (−25,50,75) × 9766 / 1500. Take the weighted mean of those three estimates with weights squared offsets, falling back to the median if the absolute difference between these two estimates is ≥0.03. Assign to each track whose linearly interpolated sine differs by <0.012.
3. In either orientation of the two tracks let u be the anchor track sine and v the other, both at anchor time t. Require t at least 1 s inside both ends of the common range. On both tracks require consecutive bracketing centers ≤60 s apart, using zero span for an exact center. Require v−u ≥0.04 and u+v >0. With α=arcsin(u) and β=arcsin(v), require (400/1500) sin((β−α)/2) / cos((β+α)/2) in [0.012,0.250] s. Among other-track marks, take the closest to t + 100(v−u)/1500 within ±6 ms inclusive, earlier wins ties. Exclude the anchor itself. These rules copy the local angle analysis behind #2834. The 100 m scale was chosen after timing inspection. No claim that this formula is a true path. Keep 407, 307 and 42 links in increasing early time. The two roles A and B denote earlier and later **waves**, respectively.
4. Convert each arrival to the nearest sample (ties to even) from 9766t plus the corresponding delay (zero at 200 m). Require B at least 80 samples after A on every receiver. Take 80 samples at offsets −40 through 39 from each pick. Also displace every pick by ±1221 samples for controls. Exclude a link for a missing sample or a value of −32768 or 32767 anywhere in those cuts. Never close a gap after exclusion.

## Scoring without the time labels

Demean each cut, multiply by the inner 80 samples of a length 82 Hann window and take a 256-point discrete Fourier transform. Keep bins in [1750,4500) Hz. Write Z for those complex values divided by their own magnitudes with exact zeros set to zero. The single-channel **phase agreement** between reference link r and a proposed pair of early i and late j is

    max over integer d from −19 to 19 of
    real mean over retained frequencies f of
    conj(Z_A,r) Z_A,i Z_B,r conj(Z_B,j) exp(2πi f d / 9766).

The two comparisons have opposite signs for the early and late phase changes. Under a stable multiplicative channel each receiver's fixed phase cancels. The short lag search tolerates alignment error and can also match noise. Average the maxima over four channels and both reference links. No amplitude weighting or use of the sign of the strongest sample.

For comparison, sum squared transform magnitudes in each of eleven half-open 250 Hz bands covering the same range. Take log(1 + sum) with natural logs, average over receivers. The level L is the average over bands. Define shape H by subtracting the least-squares straight line including intercept against band index 0 to 10. For level and shape separately predict B by adding to A at i the average B minus A difference of the two references. Score by negative Euclidean distance of the candidate from this prediction. Also score late smoothness alone by negative Euclidean distance of H at B from the average H of the late references, ignoring A. Report the phase score using only the two deeper receivers and repeating all four on each background displacement.

## Cases, rivals, and failure

Use every consecutive group of five original links. All must qualify, their early 200 m times must be in the same file minute from zero, successive such times at most 5 s apart, and all ten cuts disjoint within each receiver (centers at least 80 samples apart). No rematching or padding. Report losses in that order. Treat both outer links as the references. Given only the center A cut for the query, score the three interior B cuts. Count sole correct first choices out of all groups (ties miss). Check the phases on each deletion of a file minute, separately on each track, and after removing every group containing July 306/307 zero-based link 19 (#2834). Also report nonoverlapping groups starting at multiples of five. Denominators are groups, not individual animals, independent trials, or additional dates.

For a missing-candidate test, show two candidates. In positive trials compare the true middle to the left, then the true middle to the right. In the negative trial show only left and right. Use equal numbers of candidates in both conditions. For each method, calibrate a threshold from **the other date alone** on the maximum of the two negative scores for each usable group, pooling all groups of that date. Use the value at one-based sorted rank ceil(0.9 n). Do not adjust it for the test date. Accept only a unique maximum strictly above it. Report correct, wrong, abstention and false acceptance counts by track, plus the same false acceptance rate when taking an unthresholded choice. Use the same thresholds after deleting a test minute. Report each minute and the range after omitting one, not a click-wise confidence interval.

For an advance in discriminating packets require on **each** of three tracks ≥15 groups across ≥2 minutes, phase alone choosing the correct one of three in ≥50%, >1/3 after every minute deletion and at least 5 percentage points above level, shape and late smoothness. Require ≥50% correct accepted choices in the positive two-option trials and ≤15% false acceptance with the target removed, on each track. Count abstentions against the first requirement. The absolute cutoff can transfer badly with a different signal-to-noise ratio. Any failure prevents the broad claim. Keep the diagnostic results even if the unthresholded comparison fails.

Replay the known two-link benchmark separately. Same selection as for five but on two consecutive links only. For the assignment as given calculate phase agreement using the first link as reference for the second. Subtract agreement after exchanging just the late cuts of the two links, then average over channels. Score a win above zero, half for an exact tie. Give the analogue on both shifted backgrounds, the level-order comparator (sign of the product of level changes), and the direction of the phase score when level is wrong. These are diagnostic. They cannot rescue failure after removal.

### Implementation detail before scoring, 13:36 JST

Arrivals were recovered with the same three hashes as the earlier detector run. Entire one-minute blocks outside the range of all selected track centers may be skipped since no state crosses blocks. Number links from zero within their list. A count after deleting link 19 or a minute retains all original test cases that do not touch the deletion, without reassembling groups. The cutoff uses all eligible groups on the other date even in these diagnostics. For a case with no calibrating groups abstain, report an empty rate for a zero denominator, and treat the requirement as failed. The baseline without threshold still abstains on an exact tie. The information available to each method consists only of the cut spectra from the two references, the query and the presented candidates, with no order imported into the scores.

### Post-result bound, 13:37 JST

The three phase choices were 160/327, 108/274 and 11/27. With the correct packet removed the transferred thresholds accepted 17, 5 and 13 respectively. Can recalibration alone recover the required 50% of correct acceptances at ≤15% false acceptance? This calculation uses the outcomes themselves. It tests a limit of this decision rule on these observations, not future performance.

Retain all scores and cases. Give an oracle the entire test track, separately for each of phase, level, shape and late smoothness. The oracle can even pick a different cutoff for each file minute of that track. Use the original requirement of strictly exceeding a cutoff, still abstaining on a tied maximum. Compare a single cutoff on each track to one per minute. In either case cap total false calls at floor(0.15 × number of groups) per track. Maximize the total count of correct acceptances in the two positive trials per group. Do not penalize wrong guesses on those trials. Report the minimum possible number of false acceptances if at least half of positive trials must be answered correctly, or unattainable if even issuing every unique maximum gives fewer. Use all groups and repeat on the planned subset starting at multiples of five independently.

For a homogeneous set the events which contribute a success are the central score repeated once for each strictly beaten neighbor. An absent case contributes the larger neighbor score once unless tied. Enumerate accepting everything (cut zero distance below the smallest score, equivalently minus infinity) and thresholds at all distinct eligible absent scores. For an assigned false budget it suffices to choose the smallest threshold respecting it. For the more generous rule, combine the per-minute options by integer dynamic programming over total false counts, retaining the best number correct at every budget. As a check separately enumerate all distinct acceptance patterns in descending score order, adding tied observations as a unit. Verify that the transferred choices are within the relevant bounds. No change of case definition or receiver selection, no credit for success on a subset alone. A failure would rule out every such monotone threshold for these fixed scores and cases. Changing the score itself, conditioning on a feature other than minute, or a different task could change the conclusion.

### Let the runner-up matter too, 13:39 JST

After seeing that separate phase cutoffs by minute could recover at most 181/654, 93/548 and 4/54 positive trials with ≤15% of negative trials accepted, consider the objection that confidence should depend on the **gap** to the other candidate. Is the failure specific to using only the top score? Keep the same trial scores, exclusion counts, outcome definitions and full track budgets. This is a post hoc mathematical stress test on the same examples.

First allow a cutoff on the difference of winner and runner-up instead of the winner. Then give an oracle every acceptance rule weakly increasing with winner score and weakly decreasing with runner-up score. It may choose a different rule by minute, even after seeing the correct answers. Require a common rule in each minute for both positive and negative trials. No features besides these two scores and minute. It must still select the unique winner or abstain. Ties cannot earn credit or cost a false acceptance. On each track maximize correct answers at the same floor(0.15 n) false budget, where n is the number of groups. Report phase, level, shape and late-only scores on all groups. No change in any earlier verdict, even if a broader rule can now meet the criterion with hindsight.

For each positive trial in which the true option wins, form a benefit point (winner,runner-up). Ignore incorrect or tied positive choices since they cannot earn credit and there is no penalty. A negative trial with a unique winner gives a cost point. At each distinct winner value, an allowed rule accepts a prefix of the distinct runner-up values in ascending order, including the option to accept none. This prefix cannot shrink as the winner increases. Use dynamic programming in ascending winner order with the best correct count for each prefix and false budget. Before adding a score group take the cumulative maximum over prefixes. Accumulate rewards and costs up to each chosen prefix, adding all ties at once. Finally combine per-minute options under the track budget as before. Check against all small monotone decision regions on artificial tied data. Verify the broader class never gives a worse bound than either single cutoff. A failure excludes the stated family of acceptance rules on these observed scores. It cannot rule out changing which candidate wins or using other information.

## Rounding audit after review, 25 December 2026

[The independent recount by @GusevV1987](https://github.com/DenisSergeevitch/whales2human/pull/2838#issuecomment-8070834333)
reported 405–409 links for 303/304 and an integer-lag limit of 239 rather than 238
under one reading of nearest-even rounding. This is a reproduction on the same 7 July
and 19 August recordings. No new encounter or timing label. We know their result.
If the detector peak is a half-integer but the value from steps 1 and 4 is below it,
the two rounding sites can explain the difference even with identical links.

Before rerunning, retain the original counts and compare three readings on each
machine's own link list. Do not change the sweep, color, timing, pairing or minute
selection. First use the declared calculation. Then round the detector's native
block-local peak to nearest even before conversion to seconds and float32 delays,
adding the block start in samples. The third check changes only the 275 m early
pick on 303/304 at 7539.6538 s (200 m time within 0.0001 s, require a unique match)
to the native reading, keeping everything else as in the first. If absent or ambiguous,
report that fact. Do not identify this pick by row number on another reconstruction.
For this pick show the native value, the stored result and the difference from
73632247.5 samples using exact arithmetic on the stored binary inputs.
Count changed integer picks by track. Use the same exclusions and recompute thresholds,
integer-lag counts and continuous-lag bounds under each reading. Report if the limit
reaches half the correct assignments at the original 15% false budget. Keep a changed
link count visible as a diagnostic only. Do not select an implementation to recover
a preferred score.

### Four borderline detections, 25 December 2026

After running the comparison above, separate the reviewer's other explanation.
Use the four July 200 m times they reported, in order, 6903.7438, 6974.0700,
7076.7715 and 7531.3333 s. Require exactly one detection within ±0.0001 s of
each before the color screen, otherwise skip this check and print the counts.
Force only those four keep bits to each of 0000 through 1111 (1 means in).
Hold all pre-screen times and direction estimates fixed. Rebuild 303/304
links and eligible five-link groups for each mask using the original stored
delays and integer lags. Report the three-way wins, two-option counts at
the unchanged August cutoff and the best monotone count with separate minute
rules and a budget of floor(0.15 n) for each new group count n. Compare
against n required correct of 2n. This isolates inclusion on 303/304.
It does not simulate a different detector implementation, vary cut positions
jointly or assess the reverse transfer to August.
