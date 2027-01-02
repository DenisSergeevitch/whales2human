# A first-half tie can hide even a perfect drifting copy

The [planned](lagdrift-plan.md) search added no flag on the two eligible printed-positive test pairs. It also missed both exact planted copies. **The negative result cannot exclude a linearly changing delay.**

## Original tracks

Using the [fixed panel and rotations](lag-plan.md), both models issued zero flags throughout, including every test deployment omission. For the two eligible positives the fitted lines yielded two held matches in total versus one at constant lag. The 2024 positive was ineligible. Context pairs have no mapped shared case.

| Panel | Eligible / total | Best held fraction, constant | Best held fraction, line | More / fewer held hits with line |
|---|---:|---:|---:|---:|
| Test positive | 2/3 | 1.12% | 2.25% | 1 / 0 |
| Test context | 7/7 | 1.72% | 3.45% | 3 / 1 |
| Development positive | 2/2 | 0% | 0% | 0 / 0 |
| Development other shared | 5/5 | 3.13% | 2.08% | 1 / 3 |
| Development context | 9/9 | 2.36% | 3.37% | 2 / 1 |

## Why the control failed

Replace B with an exact copy of A delayed by 100 ms at midpoint and increasing by 500 µs/s. Each copy stays in its source half even if shifted beyond an endpoint. All nine fitted lines (two test, seven development) matched every training click and **zero** held clicks.

Post-result check, with no change to the fit. Fixing the true planted line matched every click and beat all rotations in all nine trials. The selected lines tied that training maximum with smaller absolute slopes and intercepts below 100 ms. Their predicted delays fell increasingly short after midpoint. A ±5 ms training tolerance can admit several perfect lines with very different extrapolations. A future test could report the held range over all first-half optima.

Run `python3 -IB experiments/coepoch/lagdrift.py DIRECTORY` with DuckDB installed and the [pinned #2986 exports](lag-inputs.txt) from UNH and JASCO recordings archived by NOAA. An optional second argument locates [lag.py](lag.py). For each slope, integer interval counts bound possible matches per intercept before exact one-to-one scoring. The zero-slope intercept, training and held counts, largest rotation count and flag matched the original for every eligible pair. In [aggregates](lagdrift.csv), hits are held totals, maxima are per-pair fractions, and plant_oracle, plant_shallower and plant_early count fixed-parameter flags, smaller absolute slopes and lower intercepts respectively. Same recordings, related tracking algorithms and sparse cases limit interpretation to this timing diagnostic.
