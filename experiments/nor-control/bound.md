# The late half starts beyond the other click list

Using [T-1514's shared-click clock](../two-tags-one-whale/same_whale.py)
the [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) lists
overlap for **8.934 hours** from first to last listed clicks. The earliest
eligible late 248b group starts **199.99 minutes after** the last 248a
click. Counts inside the opposite span are identical for starts and
complete groups, with or without 60 seconds of padding at both ends.

| Query | First half | Second half |
|---|---:|---:|
| 248a | 735 / 862 | 951 / 951 |
| 248b | 1,680 / 2,291 | 0 / 1,615 |

This [bound](bound-plan.md) uses no minute table. The clock comes from
shared clicks on this deployment, so agreement with a depth fit cannot
supply an independent encounter. Internal gaps can only reduce listed
opportunity. Outside the span the recorder may still be running.
The [original gate](plan.md) still fails, but late 248b had no concurrent
listed target under this clock.

Run from repository root with the pinned export.

```sh
python -IB experiments/nor-control/bound.py clall.txt
```
