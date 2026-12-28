# The original interleaving search recovers 27 offsets and loses all 27 under joint corruption

[Replay plan](id-clockseed-plan.md) · [Comparison](id-clockflex-plan.md) · [Script](id_clockseed.py) · [112 scores](id-clockseed.csv)

The unchanged [#3534 extended union](https://github.com/raphaelorlev/whales2human/blob/428d7b2b1f33cab9f8283542b01faa92f9d2f515/experiments/interleaved-clock/search.py) recovered 27/28 original additions and 0/28 joint challenges at seeds 363900–363927. All plants succeeded. No positive scored a wrong offset. Both negatives produced zero detections, including the lists with only two copied trains. The original additions cleared the 23/28 floor. The joint challenge failed it.

| Sample | Pairs | Blank detections | Original hits | Joint hits | Two-train detections |
|---|---:|---:|---:|---:|---:|
| All | 28 | 0 | 27 | 0 | 0 |
| Disjoint date pairs 0, 13, 22, 27 | 4 | 0 | 4 | 0 | 0 |
| Omit date index 4 or 7 separately | 21 | 0 | 21 | 0 | 0 |
| Omit any other single date | 21 | 0 | 20 | 0 | 0 |

Pair 24 (date indices 4 and 7) alone missed the original target. The separately indexed [#3534 checker](https://github.com/raphaelorlev/whales2human/blob/428d7b2b1f33cab9f8283542b01faa92f9d2f515/experiments/interleaved-clock/check.py) reproduced its separated-minute counts of 0, 2, 1, 1 in table order in a local spot check. The joint condition drops the fourth mark from each of the first two copies and adds 0.5 ms/s of elapsed source time within every train, keeping the same jitter and background. This combination cannot isolate either cause. All scenarios reuse recordings from eight dates. Different seeds test artificial insertions only.

## Replay

Follow [the loss study](id-clockloss.md) for the external directory with clall.txt from Tiago A. Marques and the original tag teams including DSWP ([S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)) and @raphaelorlev's pinned search.py above. With Python 3.11.6, NumPy 2.3.5 and SciPy 1.17.1 run `python3 -IB experiments/id_clockseed.py "$INPUTS"`. The [loader](id_clockloss.py) and upstream code enforce input hashes. The wrapper also pins the loader and preserves pair order. Expected CSV SHA-256 is `bb23f7e5d0a7e5858798b69f91b3e032ae49dcd909b301855bb0fe0472c830dd`.

The CSV records the winning band's separated minutes. For positives, hit requires ≥3 and a lower edge within 2 s of the planted lag. Wrong requires ≥3 outside that tolerance. For negatives, hit means any ≥3 and wrong stays zero.
