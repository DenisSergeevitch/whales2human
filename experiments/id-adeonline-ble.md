# T-1570 repeat on 12 additional BLE dates

[Plan](id-adeonline-plan.md#replication-on-the-remaining-1152-ble-files)
frozen at b82c567a1 after [the first test](id-adeonline.md).
The SAV fits stayed fixed. All 36 UNH/JASCO recordings from the BLE
part of [SAON](../SOURCES.md#saon-adeon-onsets) passed SHA verification.
Three files per date, histories reset each file. No original evaluation
or development date recurs. Calibration of reference geometry uses
these recordings separately for each deployment. They reuse BLE
instruments. These are additional dates, not a third site.

Only four dates had at least 20 queries for each answer, exactly the
minimum. A and B denote the two most recent eligible tracks, ordered
by recency. Accuracy averages the two recalls within each day and then
weights dates equally. TA uses timing and level. TAS adds spectrum.

| UTC | AMAR | Marks | A | B | Neither | TA % | TAS % | Disjoint TA / TAS % |
|---|---|---:|---:|---:|---:|---:|---:|---:|
|2018-12-08|384|212|0|0|0|–|–|–|
|2019-01-25|384|602|0|0|0|–|–|–|
|2019-02-27|384|0|0|0|0|–|–|–|
|2019-05-17|384|7581|2411|2483|0|78.37|83.83|76.24 / 83.12|
|2019-07-06|384|1213|0|0|0|–|–|–|
|2019-08-09|384|24|0|0|0|–|–|–|
|2019-10-13|384|200|0|0|0|–|–|–|
|2019-10-28|384|6018|1138|2345|1|73.43|80.99|71.00 / 78.94|
|2020-01-26|705|4395|687|1031|839|81.03|88.41|79.37 / 86.10|
|2020-03-22|705|268|0|0|0|–|–|–|
|2020-06-26|705|1809|0|0|0|–|–|–|
|2020-07-06|705|7661|1082|1986|2318|83.19|91.29|78.60 / 89.76|

**Conditional choice passed.** TA 79.00%, TAS 86.13%, gain 7.12
points (unrounded inputs). Gains were 6.51 and 7.74 points by
recorder and 6.80–7.68 points omitting each date. Disjoint queries
gave 76.30% and 84.48%. Swapping spectral evidence gave 42.60%.

**Rejection passed pooled on these dates.** Counts use original supplied
histories. Correct coverage divides hits by 13,163 answerable queries.
Precision includes wrong assignments when neither candidate matches.

| Rule | Hits | Wrong A/B | False neither issues | Coverage | Precision |
|---|---:|---:|---:|---:|---:|
| .80/.20 gate |1943|11|33/3158|14.76%|97.79%|
| .95 direct |5903|83|47/3158|44.85%|97.85%|

Direct false issues were 0/1 on 384 and 47/3157 on 705. Thus the
1.49% pooled rate tells us almost nothing about rejection on 384.
Omitting one day at a time gave 27.27–34.68 points more coverage,
97.35–98.24% precision and 1.38–1.79% false issues. This leaves the
original BLE miss of the 2% limit intact. Neither means outside the
two candidates, including older known tracks.

**Five consecutive decisions remain fragile.** With fixed seed identities
and history updates from its own decisions, direct got 2408/2450
issued suggestions right, withheld 6675/9109 answerable marks, and
issued on 16/1201 others. Only 107/2062 blocks were entirely correct
(4/639, 19/481, 10/304, 74/638 in date order). Forced TAS got
6103/8193 issued right and 265 complete blocks, versus 189 for TA.
Complete blocks require withholding on outside marks. Correct starting
histories and offline inferred reference marks are assumed. In step
two onward the seed order can differ from training recency order.
No individual identities or live detection performance are established.

## Replay

First follow [the original setup](id-adeonline-replay.md). Place the
36 BLE files from [the manifest](adeon-onsets/files.csv) under
../inputs/ADEON1152 by basename using the same NOAA URL convention.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -IB experiments/id_adeonline_ble.py ../inputs/ADEON1152 ../inputs/ble-rep
python3 -IB experiments/id_adeonline_repeat.py ../inputs/adeonline-data ../inputs/ble-rep ../inputs/ADEON1152
```

A separate reconstruction from cached features confirmed history
indices, SAV fits, daily scores and omission counts. It did not
independently validate audio extraction or reference labels.
