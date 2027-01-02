# Paired clock errors and arrival order

[T-4708 · Argument and exact bounds](../../theories/current/paired-clock-tails.md) · [Plan](plan.md) · [First public version](https://github.com/eugeneasib/whales2human/blob/bcb8f9ad7dc98e531c29f62ae185f3fc2b9d2d06/experiments/paired-clock-tails/plan.md) · [Expected output](expected.txt)

One known pulse, two receivers, no fit. The error tables are constructed probability distributions. There is no field sample, held-out date, identified whale, response window or absence to interpret.

From the repository root with Python 3.12 and its standard library, run

```sh
python3 -I -B experiments/paired-clock-tails/check.py
```

[check.py](check.py) needs just [sensitivity.py](sensitivity.py) and the three CSV files here. It reads no other project data and writes only to a temporary directory. No download, random seed or manual step. The output should match [expected.txt](expected.txt) and end with `All checks passed.` Tested under Python 3.12.16 on Linux.

## Main check

For each of 45 possible outside rows with weight 8, try all 45 last rows, fill the middle row from the column totals and keep nonnegative tables with zero product moment. There are 97. For each error scale, the program reconstructs the timestamps in 5 µs ticks. The reversal weight ranges from **4 to 16 out of 64**, with 13 under independence. Every comparison is decided. The transpose check preserves the absolute differences but swaps 12 and 8 reversed units for one table. This is an example of information loss, with no assertion that the transpose contrast is maximal.

A separate count uses the corners in the proof. For each integer t from 0 to 8, choose x and z from 0 through t, set w = t − x and y = t − z, and require each outside row and column to leave a nonnegative remainder. The counts by t are 1, 4, 9, 16, 25, 24, 13, 4 and 1. The proof, rather than the table count, establishes the continuous range.

## Three checks on interpretation

1. **[32 clock settings](clocks.csv).** At a true 1 ms gap, shared, independent and opposite signs in the simpler two-point model yield 0%, 25% and 50% reversals respectively. With rare opposing errors it is 0.5%. The last two laws have equal difference RMS, yet the reversal risks differ by a factor of 100. Treating RMS as a strict bound and requiring a measured gap greater than twice s in magnitude fails. For rare errors at 1 ms this rule decides just 100 of 10,000 weight units, of which 50 are wrong. Empty risk cells mean no decisions. These are exact weights.
2. **[27 propagation settings](travel.csv).** For a 908 m direct path with total range uncertainty of 2 m and speed from 1,490 to 1,510 m/s, the hypothetical prediction error is −5.339 to +5.411 ms. This separate illustration assumes an emission time and direct path. It gives no measured error distribution. The check enumerates both endpoint shifts, sound speeds and rounding signs with rational arithmetic. Monotonicity puts the extrema at the endpoints.
3. **[Five hypothetical sample sizes](zero.csv).** Even if 48 independent identical binary trials had zero failures, the exact one-sided 95% upper limit would be 6.05%. At least 59 such trials are needed for a limit of 5% or less. Four reception paths per emission do not give four independent trials by default. The script checks direct inversion against bisection and the threshold by rational powers. There is no assumption of observed zero errors.

The three CSVs are regenerated and compared byte for byte. All clock checks use an alternative integer implementation. The two-point examples were explored first. The three-point extension holds correlation and marginal distributions fixed, which the first contrast did not do. Both are exploratory. We corrected a link label and made the primary sign rule explicit after the check. No constant or result changed.

## Credit and limits

Jörg Rychen and colleagues, [WhaleSonic, ETH Zürich, 2026](https://doi.org/10.3929/ethz-b-000722140), [S09 and full credit](../../SOURCES.md#s09-whalesonic), [edition 1.0, CC BY 4.0](https://www.research-collection.ethz.ch/items/60a97bc2-7cd8-48c4-b709-871439e31592). Only the public [documentation, sections 2–4](https://www.research-collection.ethz.ch/server/api/core/bitstreams/a6133741-708a-4160-90e6-0ccc51df0a5d/content) was needed for instrument scales and counts, checked 29 December 2026. No software package from the archive was used.

The bottom recorder examples use 200 kHz and the reported 2.5–6.6 ms RMS range relative to UTC. The separate buoy illustration uses 100 kHz, a 1 µs timing allowance and the reported 20–908 m path range. The documentation describes 180 test emissions overall and 48 emissions with 192 paths in the buoy validation. We neither add these groups nor use the buoy trials to estimate bottom clock performance. All probability laws, hard allowances, intermediate parameter choices and calculations here are our own. Performance on recordings is unknown.
