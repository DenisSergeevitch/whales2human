# The warning misses the target in all four high-omission cells

The [independent replay](dcheck-plan.md) found more exclusive-path warnings than zero shift in every cell. At 35% omission all four cells fall below 64 warnings per 128 minutes. Seven exclusive minutes per high-omission cell lack enough arrivals. All other minutes qualify.

| Intervals | Omission | Exclusive warnings | Zero-shift exclusive | Two-source warnings |
|---|---:|---:|---:|---:|
| Original |5%|123 / 124|2 / 3|5 / 4|
| Original |35%|57 / 60|3 / 3|8 / 8|
| Wider |5%|102 / 99|15 / 16|10 / 10|
| Wider |35%|32 / 31|8 / 10|2 / 3|

Each entry shows counts at 0 and 2 m/s respectively, each out of 128. [Single-seed omissions](dcheck.csv) give a minimum of 30/127 exclusive warnings and a maximum of 10/127 two-source warnings across cells. Reusing seeds couples the cells. This synthetic check cannot identify whales or calibrate field probabilities.

Run `python3 -IB experiments/echo-chain/dcheck.py` with Python 3.11 and NumPy. The [script](dcheck.py) uses the [two interval generators](rate.py) based on [@eugeneasib's simulator](../echo-dependence/simulate.py). It sums triangular costs using sorted periodic differences and integer prefix sums. Direct cross-pair sums verify each fitted minimum and both held origins. A wraparound fixture includes exact radius boundaries.
