# A better delay estimate can still join unrelated clocks

[Plan](tie-plan.md) · [Code](tie.py) · [Scores](tie.csv) · [Earlier failure](lagdrift.md)

**The repair recovered all nine missed artificial copies.** The original
fit chose the shallowest slope among lines matching the most clicks in
the first half. We now prefer the smallest sum of absolute timing errors
on those matches. Both rules matched all 842 training clicks. On the
held halves the count rose from zero to 727 of 727, including 134 in
the two test examples. [These copies](tieguard.md) are planted on known
streams after catalogue selection. No animal identity was verified.

## Detection and delay accuracy

A flag requires at least half the shorter stream in each half to match
within 5 ms, beating 19 rotations on the held half. Recovery also requires
the predicted delay to be within 5 ms of truth at both held boundaries.
Each row uses the same 24 artificial source streams with a different
treatment. Each cell gives flags / recoveries.

| Treatment | Original | Residual tie rule |
|---|---:|---:|
| Exact straight delay | 0 / 0 | 24 / 24 |
| Uniform jitter up to 2.5 ms | 6 / 0 | 24 / 24 |
| Same jitter and every fourth copy removed | 6 / 0 | 24 / 24 |
| Shuffled gaps | 0 flags | 0 flags |

An [independent integer replay](tieind.md) reproduced all 192 decisions,
including fitted parameters and rotation maxima. [Between grid points](tieoff.md)
all 24 clean straight copies still passed. Bending the delay by 2.5 ms
in either direction left 24 flags but only eight accurate recoveries per
direction. With these seeds no copy crossed the midpoint, so separate
clock splits did not exercise that boundary.

## Why an identification system should abstain

[Independent regular clocks](tiefoil.md) at the same 800 ms period
produced 24 false flags in 24 trials lasting 101 seconds. At 96 seconds
they produced none. The first rotation then moves the stream by exactly
three periods, making a strict win impossible. With up to 0.5 ms of
independent interval noise at 101 seconds the new rule still flagged
17 of 24. Rotation outcomes depend on the chosen duration.

After those failures we [froze an additional veto](tiealias-plan.md).
Abstain if a delay at least 100 ms away at the midpoint can still
match at least 90% as many training clicks. On [fresh seeds](tiealias.csv)
this removed all 70 false flags across six clock settings, **and all 75
flags on genuine regular copies** across four distinct settings. The
regular copy panels reuse A when only the independent B period changes.
Irregular straight copies retained 24, 24 and 22 correct recoveries out
of 24 for exact, noisy and thinned streams. Two thinned flags missed the
accuracy target. A separate count over the lag grid verified the veto
on all 217 flagged examples. These repeated scenarios give no field
error rate. The algorithm still needs validation before filtering on
recordings with an independent source reference.

## Replay

From repository root with Python 3.11 run

```sh
for check in tie tieind tiefoil tieoff tiealias
do
  python3 -IB "experiments/coepoch/${check}.py" || exit 1
done
# Only this prior-plant replay needs the four exports and DuckDB.
python3 -IB experiments/coepoch/tieguard.py "$INPUTS"
git diff --exit-code -- experiments/coepoch
```

[Setup, hashes and credits](lag.md#replay) for @lemonleks' derived
[S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) click tables from UNH
and JASCO via NOAA NCEI. The five synthetic checks use no recordings.
[Competing-delay code](tiealias.py) preserves the primary rule as a
separate output.
