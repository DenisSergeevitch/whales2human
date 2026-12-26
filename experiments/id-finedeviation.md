# One historical exception can change the fractional decision

All five frozen tie conventions reproduce zero catalogue errors on 1,753 broad #2540 slots. From either low/low or minimum residual, changing **only clip 31** on 23 January 2005 moves the calibration limit from 0.827865 to 0.830691 samples. The unchanged distance 0.830275 now passes. Clip 216 on 3 February receives 5560 against catalogue 5561. The original high/high convention requires five exceptions.

|Scale/offset rule|Minimum for 172/185|Changed clips in one example|Minimum for 172/196 and jointly|Additional clip|
|---|---:|---|---:|---|
|High/high|5|22, 32, 33, 170, 172|6|30|
|High/low|2|22, 32|3|30|
|Low/high|2|170, 172|3|178|
|Low/low|1|31|2|178|
|Minimum residual|1|31|2|178|

Each last-column extension preserves all earlier choices and triggers both errors in one [full replay](id-finedeviation-checks.csv). The second comparison alone requires that many changes, proving the joint minimum. Both errors reuse one query and reference 172. Only 172 among the changed clips participates directly in the target comparisons. The other changes affect calibration. The remaining 15 [candidate errors](id-finedeviation-search.csv) on query 283 are impossible under all five origins. The other 1,736 slots inherit the [previous exclusion](id-audioguardfinebound.md).

Following the [plan](id-finedeviation-plan.md), the search minimizes changed center sets relative to each separate convention. For fixed evaluation cost the closest unique wrong winner suffices because calibration excludes the evaluation components. Conditional maxima per historical triple bound both successive medians from above. Each retained example uses one assignment per clip throughout. Reverse traversal at one lower budget found no solution. All baseline limits, distances and decisions match finepolicy, and the original minima match fineminimal. See [set changes](id-finedeviation-witnesses.csv), [daily medians](id-finedeviation-medians.csv) and [wrong offers](id-finedeviation-replay.csv).

These adversarial minima describe the finite published tie sets and reused broad panel. They estimate neither the frequency of local exceptions nor the true emitter. No common rule tested here makes these errors on its own.

From the repository root with the [replay inputs](id-fineminimal.md#replay), rerun [the script](id_finedeviation.py). The [independent enumeration](id_fineminimal_check.py) checks the two finite minima from every policy.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_finedeviation.py ../inputs
```
