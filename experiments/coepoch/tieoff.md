# A small bend separates detection from delay recovery

The [planned sensitivity test](tieoff-plan.md) failed on both curved shapes. Breaking training-count ties by lower absolute residual flagged all 24 clean copies under each bend, yet only 8 of 24 met the delay tolerance at both held boundaries. Straight lines halfway between slope grid points retained 24 of 24 clean recoveries.

Each entry gives **flags / recoveries** among the same 24 simulated streams. Recovery requires a flag and delay within 5 ms of the unrounded truth at the midpoint and end. Noise is uniform integer jitter within ±2.5 ms. Deleted keeps that jitter and drops every fourth copy starting at index zero.

| Shape | Tie rule | Clean | Noise | Deleted |
|---|---|---:|---:|---:|
| Grid | Original | 0 / 0 | 6 / 0 | 6 / 0 |
| Grid | Residual | 24 / 24 | 24 / 24 | 24 / 24 |
| Between | Original | 0 / 0 | 5 / 0 | 3 / 0 |
| Between | Residual | 24 / 24 | 24 / 24 | 24 / 23 |
| Up | Original | 0 / 0 | 11 / 11 | 10 / 9 |
| Up | Residual | 24 / 8 | 24 / 13 | 24 / 14 |
| Down | Original | 0 / 0 | 11 / 10 | 10 / 9 |
| Down | Residual | 24 / 8 | 24 / 10 | 23 / 11 |

Between adds 12.5 µs/s to each grid slope. Up and down additionally bend the delay by ±2.5 ms at each endpoint, with zero bend at midpoint. A straight line fitted early can miss the later turn while matching enough clicks to flag. Relative to between, each bend lost 16 clean recoveries with no gains under the residual rule. Neither rule flagged any of the 24 shuffled foils.

All streams use their own observed times for splitting. No retained copy actually crossed the midpoint, so these simulations leave crossing sensitivity untested. All grid and foil streams matched the [original generator](tie.py) after rounding to microseconds. The repeated streams cannot establish physical reflection rates or field performance.

Run `python3 -IB experiments/coepoch/tieoff.py` from the repository root. An optional first argument specifies the path to `tie.py`. In the [counts](tieoff.csv) old and new mean original and residual respectively. Gains and losses compare recoveries to the between line on the same stream and arm.
