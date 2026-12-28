# A fixed residual limit rejects more mixtures at a higher solo cost

With the maximum residual from the 14 original isolated clicks held fixed, the veto removed **79.93% of prior mixture offers and 27.64% of correct solo offers**. Local calibration removed 44.21% and 7.59%, respectively. The difference between rejection rates increased from 36.62 to 52.29 percentage points. The fixed rule rejected a higher fraction of mixture offers than correct solo offers in all 45 pairs, including each of the 39 with at least one donor combination correctly classified on both solos.

## Same opportunities, one change

The [plan](id-bandnull-frozen-plan.md) keeps the [transfer sample](id-bandnull-transfer.md), within-pair delay templates excluding both donors, waveform processing and 25 mixture settings. The only change is the acceptance ceiling. The [original pair](id-bandnull-residual.md) gives 0.03293495129697365 from five W and nine O template clicks, verified from audio. The fixed limit was stricter than the local one in 1,181 of 1,806 donor combinations. These five evaluation episodes share the same deployment, and their local results were already known.

| Rule | Correct solos | Wrong solos | Solo holds | Mixture offers | Mixture holds |
|---|---:|---:|---:|---:|---:|
| Before residual veto |3,213|31|368|35,213|9,937|
| Local limit |3,012|22|578|16,513|28,637|
| Fixed limit |2,411|0|1,201|6,186|38,964|

The fixed limit removes all 31 wrong solo assignments but loses 802 correct ones. Of 9,030 sums at each O level relative to W, 4,114 still pass at −12 dB, 1,007 at −6, 182 at equal level, 308 at +6 and 575 at +12. Counts reuse donors. Rates below weight each pair equally within its episode, then each episode equally, using prior correct solo offers and prior mixture offers as separate denominators.

| Episode | Pairs | Fixed correct solos | Fixed mixture offers | Correct solo loss | Mixture rejection |
|---|---:|---:|---:|---:|---:|
|1204|12|324|89|44.24%|98.27%|
|1252|4|1,048|2,585|25.74%|91.78%|
|1258|5|185|1,220|3.33%|43.45%|
|1291|13|469|607|34.48%|89.12%|
|1404|11|385|1,685|30.43%|77.05%|

Leaving out one episode at a time gives 75.35–89.05% mixture rejection and 23.50–33.72% correct solo loss. The paired difference remains 48.85–55.33 points. Among combinations with both original solos correct, the fixed rule keeps 2,060 of 2,826 solo answers and allows 5,196 of 30,407 previous mixture offers. Weighted mixture rejection and solo loss are 80.69% and 32.68% (local 46.75% and 8.66%). The fixed difference is 43.46–51.16 points after omissions.

The directional test passes on both panels. The two limits yield substantially different coverage. Whether the added refusals are acceptable depends on the costs of misses and false offers. The known digital contributions are synthetic. Solo agreement uses worksheet membership. No source count, natural mixture prevalence or transfer to a new deployment is established.

[Code](id_bandnull_frozen.py) · [Pairs](id-bandnull-frozen-pairs.csv) · [Episode and omission checks](id-bandnull-frozen-summary.csv) · [Level and offset counts](id-bandnull-frozen-grid.csv). All original and local pair counts reproduced. Run `OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_bandnull_frozen.py ../inputs` with NumPy, SciPy, soundfile and [T-914 inputs](stereo-caller-label.sha256). T-2538 exploratory replay by @alitsvin with Codex. Credit to @egbred for M1, DSWP, Sharma et al., Paradise et al. and Assayag et al. for S07/S19A.

[Counting distinct clicks](id-bandnull-solos.md) reduces 31 repeated mistakes to five. At equal coverage, the advantage over normalized correlation turns on one click. [Rotating the calibration pair](id-bandcopy-origin.md) reduces the rejection gap for all 45 alternatives on their matched test episodes.
