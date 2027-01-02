# Five distinct clicks account for all 31 wrong solo assignments

The [fixed residual veto](id-bandnull-frozen.md) removes errors on **five distinct peaks in four rows, four pairs and three episodes**. Each belongs to an O worksheet row and is assigned W for every eligible partner exclusion. The advantage over normalized cross-correlation (NCC) at equal volume comes from just one click, 1280 rank 4. Without episode 1258 both methods have zero errors. The [planned](id-bandnull-solos-plan.md) strict advantage therefore fails.

| Episode | S07 clip and mark rank | Repeated errors | Partner exclusions tested |
|---|---|---:|---:|
|1258|1280 rank 4|6|6|
|1291|1330 rank 1|4|4|
|1291|1334 rank 4|5|5|
|1404|1421 ranks 4 and 5|16|8 per click|

Across 90 rows with 572 isolated peaks, 38 peaks lose at least one fold to insufficient template separation, including six with no eligible fold. Of 566 supported peaks, only three alternate between a correct answer and a refusal as the omitted partner changes (1418 rank 1, 1304 rank 3 and 1313 rank 1). None switches directly between W and O. Peak positions are distinct within each row and the 90 rows use different crop components. The same day and episode can still induce dependence.

## Equal episode quotas

Use the lowest eligible withheld partner rank for one representative per click. This produces 516 correct, five wrong and 45 held. The fixed rule keeps 382 correct, loses 134 correct and removes the five wrong. Every control keeps the same number of original offers per episode using only the scores for selection.

| Episode | Supported clicks | Original offers | Kept | Fixed errors | Distance errors | NCC errors |
|---|---:|---:|---:|---:|---:|---:|
|1204|136|124|80|0|0|0|
|1252|106|104|95|0|0|0|
|1258|46|44|42|0|1|1|
|1291|158|142|93|0|1|0|
|1404|120|107|72|0|1|0|
|All|566|521|382|0|3|1|

Uniform thinning gives 3.61 expected errors. With all 3,612 repeated folds, 3,244 issue before the veto. At 2,411 retained offers the error counts are zero for the fixed rule, 18 for shortest delay distance, five for highest NCC and 22.26 expected under uniform thinning. The five NCC errors are fractional credit across six identical scores for the same peak. Distance retains errors after every single omission on both panels.

Split tied cutoff blocks uniformly. M1 uses a 1/32 sample grid, so template median distances lie on a 1/64 sample grid. A post-score precision check uses exact grid ticks for distance and retains the original floating calculation as distance_float. Fractionally weighted distance rows change from 10 to 53 unique and 115 to 312 repeated, with identical total errors. NCC has zero fractional rows on unique clicks and 56 on repeated folds. These quotas require the complete batch. Correctness refers to inherited row membership, without independent caller validation.

[Click counts](id-bandnull-solos-clicks.csv) · [Folds](id-bandnull-solos-folds.csv) · [Support](id-bandnull-solos-support.csv) · [Quota and omissions](id-bandnull-solos-quota.csv). The [script](id_bandnull_solos.py) reproduces the original and fixed solo counts by pair. Run `python3 -IB experiments/id_bandnull_solos.py ../inputs` using NumPy, SciPy, soundfile and [T-914 inputs](stereo-caller-label.sha256). T-2538 follow-up by @alitsvin with Codex. Credit to @egbred for M1, DSWP, Sharma et al., Paradise et al. and Assayag et al. for S07/S19A.

[Timing and duplicate audit](id-bandnull-labels.md) · All 566 supported click times match between exports. Two of the five disputed peaks recur in other crops. Neither is used there as a second accepted observation.
