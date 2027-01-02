# Two independent clocks can pass both delayed-copy rules

[Plan](tiefoil-plan.md) · [Code](tiefoil.py) · [Counts](tiefoil.csv)

Both rules flagged **24/24 independent periodic pairs at 101 seconds**
and **0/24 at 96 seconds**. Every pair passed both half-count gates.
Only the rotation veto rejected the shorter examples. With a held
duration of 48 s the first rotation shifts by 2.4 s, exactly three
800 ms periods. The 60-period held list is unchanged modulo its
duration. At 101 s the rotation step is 2.525 s. Neither a shift
nor its wrapped counterpart in the 19 controls is closer than 25 ms
to an integer multiple of the period.

Even without jitter there are at least two continuous phase offsets
within ±1 s for every pair, ignoring finite endpoints. A grid rule
can pick one by its tie convention. An independent clock with the
same period and another phase can produce the same observations as
a delayed copy over the shared interior.

| Nominal A / B interval (ms) | Uniform gap error (ms) | Count-first flags /24 | Residual tie-break flags /24 |
|---|---:|---:|---:|
| 800 / 800 | ±0.5 | 22 | 17 |
| 800 / 800.4 | ±0.5 | 5 | 17 |
| 800 / 800 | ±5 | 2 | 1 |
| 800 / 800.4 | ±5 | 2 | 1 |

The noisy runs all lasted 101 s. Both streams drew independent
interval errors. In the 800/800.4 ms narrow-error arm the residual
tie-break introduced 16 flags and lost four. Every flag is false by
construction. Reused seeds, synthetic paces and selected durations
preclude a field error estimate. The [shuffled-gap control](tie-plan.md)
tests a different rival. Timing alone cannot settle copy status here.

Run `python3 -IB experiments/coepoch/tiefoil.py` from the repository
root with [tie.py](tie.py) alongside the script. Its directory can
also be supplied as an argument. No recordings are used.
