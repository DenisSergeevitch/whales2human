# The planted copies support all four starts with bounded slope

[Plan](id-clockpath-plan.md) · [Code](id_clockpath.py) · [Pair counts](id-clockpath-pairs.csv) · [Summary and date omissions](id-clockpath-summary.csv)

All 28 mixtures met the three-start requirement using just the
copied timestamps at the intended lag under the [flex rule](id-clockflex-plan.md).
In the joint challenge, fixing the slope at zero left eight such
mixtures. This establishes that the intended paths suffice. It
does not measure which offset wins a search or how often unrelated
marks pass.

| Addition | Slope | Passing trains with 7 copies | With 8 copies | Mixtures with ≥3 starts | Disjoint date pairs |
|---|---|---:|---:|---:|---:|
| Original | Zero | — | 112/112 | 28/28 | 4/4 |
| Original | Bounded | — | 112/112 | 28/28 | 4/4 |
| Joint | Zero | 22/56 | 29/56 | 8/28 | 1/4 |
| Joint | Bounded | 56/56 | 56/56 | 28/28 | 4/4 |

Omitting each input date left 5–7 of 21 joint mixtures at zero slope
and all 21 at bounded slope. These eight dates are reused across
mixtures. The 23/28 positive support floor and the predicted gain
hold on the planted starts. A full scan also needs negative controls.

## Counting paths once per start

Every placement succeeded. The four first offsets per mixture lie
within one two-second band near the planted lag and the source minute
numbers are separated by at least two. The joint arm deletes the
fourth click from each of the first two copies and adds 0.5 ms/s
within each train. The slope can vary independently across trains
within ±1 ms/s, including the planted rate.

Each source eight offers six interior omissions. With eight copies,
seven receiving subsets retain the start. With seven copies only
one does. Under the joint challenge at zero slope, 61 trains had
no passing subset pair, 25 had one and 26 had six. With bounded
slope 56 had one and 56 had six. Every passing pair retained matching
ordinals. The code checks interval intersection independently by
cross multiplication of every lower and upper bound. No background
mark, new start or reverse search contributes to these scores.

## Replay

Use the [same two pinned inputs and dependencies](id-clockloss.md)
for [@raphaelorlev's #3534](https://github.com/DenisSergeevitch/whales2human/pull/3534)
and [#1627](broken-clocks-plan.md). Credit to Tiago A. Marques,
the DSWP and other tag teams for [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
Only aggregate counts are included. No biological inference follows.

```sh
python3 -IB experiments/id_clockpath.py "$INPUTS"
git diff --exit-code -- experiments/id-clockpath-pairs.csv experiments/id-clockpath-summary.csv
```
