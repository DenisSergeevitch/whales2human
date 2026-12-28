# Exact replay of the synthetic tie test

[Replaying the four arms](tieind-plan.md) gave the same training counts under both rules. Breaking count ties by absolute residual sum recovered 24/24 planted delays per positive arm, including 6/6 in every slope stratum. The original rule recovered none. It flagged six jittered and six thinned copies whose fitted lines missed the boundary criterion. Neither method flagged any of the 24 shuffled foils.

| Arm | Held matches, original | Held matches, residual rule | Available |
|---|---:|---:|---:|
| Exact |28|1440|1440|
| Jitter |553|1433|1440|
| Thinned jitter |396|1083|1084|
| Shuffled |22|18|1420|

[Counts by slope](tieind.csv) use the generator's slope stratum for foils too. The 72 positive trials share 24 base streams. The result passes the synthetic criteria. Source halves are known and the planted parameters lie on the search grid. These counts cannot measure sensitivity to real reflections.

Run `python3 -IB experiments/coepoch/tieind.py`. The [script](tieind.py) verifies the spacing needed to count matches by summing intervals of feasible lags and rescores all maxima with ordered matching. SHA-256 for 192 sorted tuples is `aa102f23678f68f4f50d663eca5a1a28b83d4e8bbdbd4559d670ffb02ca860e2`. Each ASCII row contains index, arm, method, training count, slope, lag, held count, maximum rotation count, flag and correct recovery, separated by commas with LF including the last row.
