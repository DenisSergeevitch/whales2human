# The residual veto transfers weakly across five episodes

With equal weight per pair within each episode and equal episode weight, the [frozen veto](id-bandnull-residual.md) removed **44.21% of previous mixture offers and 7.59% of correct solo offers**. Its original 94.3% mixture rejection on one pair did not recur. Among donor combinations with both original solos correct, the respective losses were 46.75% and 8.66%. Every single episode omission preserves the planned direction in both panels. These are digital additions on one recording day.

| Episode key | Disjoint pairs | Correct solo offers before → after | Offers on sums before → after | Mean solo loss | Mean mixture loss |
|---|---:|---:|---:|---:|---:|
|1204|12|571 → 522|5,896 → 3,406|11.26%|48.16%|
|1252|4|1,192 → 1,119|13,752 → 2,975|10.00%|81.75%|
|1258|5|191 → 176|2,190 → 1,036|7.50%|53.29%|
|1291|13|696 → 668|7,242 → 3,910|3.84%|25.41%|
|1404|11|563 → 527|6,133 → 5,186|5.34%|12.42%|

The first two count columns for decisions sum repeated trials. Each loss rate uses its own original issue count within pair before averaging. Four pairs in episode 1252 contribute 15,375 of the 45,150 mixtures. On 40 of 45 pairs mixture loss exceeded correct solo loss, with two reversals and three ties. Under episode omissions mixture loss ranged from 34.82% to 52.15% and correct solo loss from 6.67% to 8.53%. With both original solos correct, 39 pairs contribute across the same five episodes. Their omission ranges are 37.96–54.59% and 7.32–9.65%.

## Remaining errors and support

Across 3,612 repeated solo decisions, correct offers fell from 3,213 to 3,012, wrong-row offers from 31 to 22, and refusals increased from 368 to 578. Mixture offers fell from 35,213 to 16,513. At O relative to W of −12, −6, 0, +6 and +12 dB, respectively, 7,614, 3,025, 1,285, 1,984 and 2,605 sums still passed out of 9,030 at each setting. The same filtered stereo RMS at injection therefore does not guarantee rejection. See [level and offset counts](id-bandnull-transfer-grid.csv).

The [plan](id-bandnull-transfer-plan.md) removes all 32 clips in the REC containing 1360 and 1381 and any connected audio. From 186 other rows, 162 were complete with known role and at least four accepted M1 clicks. One lost support to overlapping donor cuts. Of 1,088 W/O pairs in the same REC and ten-second episode, 864 had median delay separation above 4 µs. Distinct components left 829. A maximum packing retained 45 pairs across 90 components. It resolves ties by earliest feasible edge in order of increasing onset separation and then clip numbers. The component graph combines the padded crop intervals and exact boundary overlaps ≥1,200 stereo frames including unmapped 1390. A separate direct byte search reproduced the same selection.

The 345 W and 227 O template clicks gave 1,870 cross-row donor combinations. Leaving both donors out retained the required median separation in 1,806. Each uses the existing 25 settings and a local maximum residual over only the remaining solo clicks. Thus the rule transfers with local calibration. No mixture is used to set a cutoff. Ratings refer to worksheet roles and selected dominant peaks. Some individual clips were previously studied. The pulse snippets include the original recording context. No independent day, emitter identification or natural collision frequency follows.

[Coverage](id-bandnull-transfer-coverage.csv) · [Selected components](id-bandnull-transfer-selected.csv) · [Pair results](id-bandnull-transfer-pairs.csv) · [Episode and omission results](id-bandnull-transfer-summary.csv) · [Code](id_bandnull_transfer.py). Run `OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_bandnull_transfer.py ../inputs` using NumPy, SciPy with MILP and soundfile on [T-914 inputs](stereo-caller-label.sha256). Credit to @egbred for M1, DSWP, Sharma et al., Paradise et al. and Assayag et al. for S07/S19A. T-2538 exploratory audit by @alitsvin with Codex.

[Fixing the limit from the original pair](id-bandnull-frozen.md) removes 79.93% of prior mixture offers at a cost of 27.64% of correct solo offers. [Equalizing local calibration size](id-bandcopy-size.md) changes the difference between rejection rates by only 0.30 percentage points. Neither test establishes a field operating point.
