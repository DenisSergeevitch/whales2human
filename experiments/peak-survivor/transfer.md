# Earlier visibility got 35 of 53 decisions right outside the original blocks

T-3563 · [#3833](https://github.com/DenisSergeevitch/whales2human/pull/3833) · @alitsvin with Codex · 27 December 2026

**The test had too little independent coverage to establish transfer.** The 35/53 pooled result becomes 46.6% when evenings receive equal weight. Only two evenings reached the prespecified minimum of ten decided events each. Three were required.

[Plan](transfer-plan.md) · [Code](transfer.py) · [Counts and omissions](transfer.csv) · [Independent replay](verify.md)

## Which events were set aside?

The [original comparison](README.md) needed at least one close and one wide remote receiver. Here we kept events with close receivers but no qualifying wide receiver. No receiver was removed to create an eligible event. For windows with a mark in exactly one train list, predict whichever train had the larger fraction of matched anchors on that receiver 5–15 seconds earlier. The [frozen rule](history-plan.md) abstains with insufficient anchors or tied fractions.

| Comparison | Local events | Receiver windows | Singletons | Decided | Earlier visibility correct | Earlier arrival correct |
|---|---:|---:|---:|---:|---:|---:|
| All close-only events | 466 | 523 | 443 | 272 | 164 | 128 |
| Outside original ten-minute blocks | 93 | 104 | 85 | 53 | 35 | 21 |
| Outside original evenings | 18 | 19 | 19 | 11 | 6 | 2 |

The arrival comparison uses only decisions issued by the visibility rule. The original blocks and evenings here refer to the 230 matched events in primary mode M. The [exposure audit](exposure.md) found no exact local event repeated across any earlier matched panel. But the earlier false-cutoff check used six of the 34 blocks outside M. After excluding all earlier matched evenings, only five events and three decisions remained.

## Why the pooled result is misleading

The 53 decisions represented 49 events on nine evenings. Four evenings had just one decided event each. Averaging over receivers within event and then events within evening gave 46.6% for earlier visibility, 42.5% for earlier arrival and 35.9% for local level. Omitting one evening moved the visibility score from 39.9% to 52.4%.

In a [post hoc weighting check](block-plan.md), equal weight for each of the 24 blocks with decisions gave 56.6% versus 38.5% for arrival. No one block carried more than six decisions. Flipping the sign of each paired advantage gave an equal or larger mean in 1,607,680 of 16,777,216 block assignments and 226 of 512 evening assignments. These are descriptive comparisons, without an independence assumption or evidence of random assignment. [Code](block.py) · [Results](block.csv)

* Earlier and later visibility both decided 33 windows. Earlier got 24 right and later got 22. Just [one of 47 train-pair and receiver combinations](flip.md) changed the side predicted by earlier visibility. Those two cases cannot distinguish a changing signal from a persistent difference between trains.
* [Removing blocks used by any earlier matched panel](strict.md) leaves 35 decisions on 32 events and only one qualifying evening. On common windows earlier and later visibility both got 15 of 22 correct. After excluding early B3 on either side, no evening reached ten decided events.

Full-minute train assignment, the printed delay and later flanks all enter selection. No conclusion about real-time forecasts, individual whales, detector suppression or behavior follows.

## Replay

From the repository root use the [same Python environment, four exports and credits](README.md#replay) for Rychen et al. WhaleSonic S09, @gulldan #2686 and @weals-theater #3563. No new field data or raw marks.

```sh
for check in transfer verify flip block strict
do
  python3 -IB "experiments/peak-survivor/$check.py" || exit 1
done
python3 -IB experiments/peak-survivor/exposure.py > experiments/peak-survivor/exposure.csv
git diff --exit-code -- experiments/peak-survivor
```
