# Only one evening qualifies after removing matched blocks from all modes

Of the 34 blocks outside the main matched sample, six contain matched events in mode F and none in S, N or B. The [stricter exclusion](strict-plan.md) removes those six blocks. The last row also excludes early B3 use on either side after selection.

| Excluded | Blocks | Events | Windows | Singletons | Earlier decisions | Decided events | Evenings with decisions / ≥10 events |
|---|---:|---:|---:|---:|---:|---:|---:|
| M | 34 | 93 | 104 | 85 | 53 | 49 | 9 / 2 |
| All modes | 28 | 62 | 68 | 57 | 35 | 32 | 8 / 1 |
| All modes plus early B3 | 20 | 40 | 41 | 34 | 18 | 18 | 6 / 0 |

Without any matched blocks, earlier visibility gets 20/35 correct and earlier arrival gets 13/35. Equal-evening accuracies are 0.4560 and 0.3188. On 22 common decisions earlier and later visibility both get 15 correct (0.6690 and 0.6722). Only one of 31 train-pair and receiver groups predicts both sides.

Also removing early B3 leaves 10/18 and 6/18 correct (0.4524 and 0.3750). Earlier and later visibility get 8/12 and 6/12 on common decisions (0.7000 and 0.6333). One of 15 groups predicts both sides. Neither panel meets the three-evening minimum. No inference of a temporal advantage follows.

Run `python -IB experiments/peak-survivor/strict.py`. An optional argument selects [transfer.py](transfer.py). This uses the same [pinned tables](../peak-restarts/input.sha256) from @gulldan's [#2686](../who-clicks/README.md), derived from Rychen and colleagues' [WhaleSonic](../../SOURCES.md#s09-whalesonic).
