# Restoring recency order reduced complete blocks

[Plan](id-adeonline-order-plan.md) · [Daily counts](id-adeonline-order.txt)

The direct .95 model saw newest-first histories during fitting.
After each of five decisions, update only the suggested track. Before
scoring again, either keep original seed order or put the most recently
updated track first and map its prediction back to the seed identity.

| Data | Order | Hits / issued | Precision | False outside | Exact blocks |
|---|---|---:|---:|---:|---:|
| Original | Fixed | 3007/3087 | 97.41% | 64/3869 | 266/2719 |
| Original | Recency | 2882/2944 | 97.89% | 45/3869 | 230/2719 |
| Additional BLE | Fixed | 2408/2450 | 98.29% | 16/1201 | 107/2062 |
| Additional BLE | Recency | 2262/2299 | 98.39% | 12/1201 | 84/2062 |

The exploratory prediction failed. Fewer outside issues came with
fewer hits and fewer exact blocks on both sets. Exact means every
in-pair mark was correctly assigned and all outside marks withheld.
Reordering cannot refresh stale histories after abstentions. References
remain inferred. The fixed policy reproduced every prior daily count.

After [original](id-adeonline-replay.md) and [additional](id-adeonline-ble.md)
cache generation, run from repository root.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_adeonline_order.py ../inputs
```
