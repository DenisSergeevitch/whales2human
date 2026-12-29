# Equalizing path counts removes two transfer calls

The [paired thinning check](match-plan.md) met both targets in each transfer cell. Before thinning, all paired two-source minutes passed the spacing test. After thinning, 357/358 passed in the original batch and 337/339 in transfer. No exclusive minute passed before or after thinning on these paired sets.

| Batch | Missing | Speed (m/s) | Paired / seeds | False after | True after | Lowest true after one seed omitted |
|---|---:|---:|---:|---:|---:|---:|
| Original | 5% | 0 | 128/128 | 0/128 | 128/128 | 127/127 |
| Original | 5% | 2 | 128/128 | 0/128 | 128/128 | 127/127 |
| Original | 35% | 0 | 52/128 | 0/52 | 52/52 | 52/52 |
| Original | 35% | 2 | 50/128 | 0/50 | 49/50 | 48/49 |
| Transfer | 5% | 0 | 127/128 | 0/127 | 127/127 | 126/126 |
| Transfer | 5% | 2 | 127/128 | 0/127 | 127/127 | 126/126 |
| Transfer | 35% | 0 | 43/128 | 0/43 | 42/43 | 41/42 |
| Transfer | 35% | 2 | 42/128 | 0/42 | 41/42 | 40/41 |

Omitting a seed across all four cells leaves worst pooled true rates of 353/354 and 333/335 respectively. All false rates remain zero. [Counts](match.csv) report the first omitted seed's denominator among tied extremes. Omitting an unpaired seed can leave a cell unchanged.

Only seeds passing the [parent](../echo-dependence/simulate.py) in both regimes enter. At 35% missing, fewer than half qualify. Counts alone cannot explain this conditional separation, but thinning uses both simulated outcomes and known path labels. Reused seeds across cells do not supply independent trials. No animal or recording inference follows.

Run `python3 -IB experiments/echo-chain/match.py` with Python 3.11. The search sweeps open forbidden intervals. Equality at 250 ms remains feasible, including at the ±2 s endpoints.
