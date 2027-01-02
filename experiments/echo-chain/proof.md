# A continuous shift can be checked by adjacent differences

Let d be any arrival in group zero minus one in group one. Translating group one by s leaves distance |d−s| for that pair. Each d excludes the **open** interval (d−250000,d+250000) in microseconds. If neither endpoint of the allowed domain [−2000000,2000000] survives, a feasible point must lie between consecutive sorted differences a,b with a+250000 ≤ s ≤ b−250000. Checking those closed gaps against the domain covers even a single feasible point. The [script](proof.py) tests equality at each endpoint and inside the domain, then moves one difference by one microsecond to eliminate the last feasible point.

On repeat seeds 102128–102255, the [planned check](proof-plan.md) removes all 341 exclusive-path passes and retains all 507 two-source passes out of 512 opportunities each. Counts above 241 retain none. Counts above 168 retain 196 two-source passes, all at 5% omission.

| Omission | Speed (m/s) | Two-source retained / all | Retained after paired thinning |
|---|---:|---:|---:|
| 5% |0|128/128|127/127|
| 5% |2|128/128|127/127|
| 35% |0|126/128|42/43|
| 35% |2|125/128|41/42|

Paired thinning produces zero exclusive-path flags in 339 comparisons. Across [all cells](proof.csv), the worst two-source rate omitting one seed is 124/127 before thinning and 40/41 after it. Both panels meet the synthetic criteria. Seeds recur across cells. This checks a constructed spacing constraint with supplied path labels. No animal-specific bound follows.

Run `python3 -IB experiments/echo-chain/proof.py` with Python 3.11 and [@eugeneasib's generator](../echo-dependence/simulate.py). No external inputs.
