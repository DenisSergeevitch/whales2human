# The receiver step limit cost three mixtures on each arm

[Plan](id-clockwins-plan.md) · [Code](id_clockwins.py) · [Pair audit](id-clockwins-pairs.csv) · [Totals](id-clockwins-summary.csv)

On the [transfer lists](id-clocktransfer-plan.md), the intended copies
alone supported three separated starts in **36 of 40 attempts** on
both arms. That exceeds the 23/28 fraction for positive support. The
same three mixtures fell short because of intervening marks. All
156 planted trains per arm admitted a timing fit. The fourth missed
attempt, index 4, lacked a qualifying placement within 40 draws.

| Arm | Surviving copies per train | Trains | Timing failed | Only rank limit blocked | Passed |
|---|---:|---:|---:|---:|---:|
| Original | 8 | 156 | 0 | 18 | 138 |
| Joint | 7 | 78 | 0 | 15 | 63 |
| Joint | 8 | 78 | 0 | 6 | 72 |

Joint removes click four from each of the first two copies and
adds 0.5 ms/s within every train. The last two retain all eight
marks. The two sets differ in placement, so their rates alone
cannot isolate deletion effects. Indices 0, 20 and 37 retained
two, two and one starts respectively in each arm. Omitting either
date code of any pair leaves 35–36 supported mixtures in 39 tries.

## What this checks

We enumerated all allowed seven-subsets beginning at the intended
timestamps. Timing requires one common slope per path within ±0.001
and first-relative errors ≤2 ms. The same path must advance by at
most three positions per source step in the combined receiving list,
six across the omitted mark. We checked slope bounds by pairwise
cross multiplication. An independent calculation using direct
interval intersection and ranks from background counts reproduced
all 312 train classifications.

This is conditional on the known starts, draws and jitter. Background
marks affect rank but cannot substitute for copies here. A full
search could find competing offsets or other supporting marks.
Calendar codes are proxies, and these synthetic outcomes cannot
establish animal identity or field error rates.

## Replay

Follow the [pinned S429C and search instructions](id-clockloss.md#replay).
The [shared loader](id_clocktransfer.py) supplies tag pairs only.
Credit to Tiago A. Marques and the original tag teams, @vezmenov for
#1627 and @raphaelorlev for #3534.

```sh
python3 -IB experiments/id_clockwins.py "$INPUTS"
git diff --exit-code -- experiments/id-clockwins-pairs.csv experiments/id-clockwins-summary.csv
```
