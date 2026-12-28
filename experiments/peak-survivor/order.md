# A single event changes the night average

The [independent recount](order-plan.md) finds 230 matched events. Close windows contain zero, one or two represented trains in 30, 239 and 1 cases respectively. Wide counts are 9, 102 and 190. All singleton windows have distinct order and level predictions.

| Window | Rule | Correct / singletons | Equal evenings | Omit one evening | ≥10 events per evening |
|---|---|---:|---:|---:|---:|
| Close | Earlier remote | 124/239 | 0.3893 | 0.3357–0.5190 | 0.5190 |
| Close | Earlier local | 106/239 | 0.6045 | 0.4726–0.6638 | 0.4726 |
| Close | Higher level | 104/239 | 0.3446 | 0.2657–0.4595 | 0.4595 |
| Wide | Earlier remote | 57/102 | 0.6604 | 0.5472–0.7472 | 0.5472 |
| Wide | Earlier local | 47/102 | 0.3591 | 0.2993–0.4788 | 0.4788 |
| Wide | Higher level | 43/102 | 0.5446 | 0.3928–0.6235 | 0.3928 |

In the 122 close order reversals, remote order wins 70 and local order 52. The 54 wide reversals split 32 and 22. Event counts across the four evenings are 60, 102, 43 and 1 for close windows and 26, 51, 15 and 1 for wide. On the smallest evening remote order loses the close comparison and wins the wide one. The close result fails the planned all-evening test.

Run `python -IB experiments/peak-survivor/order.py` from the repository root. [The script](order.py) uses the [parent rational projection reader](../peak-restarts/check.py) and [pinned tables](../peak-restarts/input.sha256) from @gulldan's [#2686](../who-clicks/README.md), derived from Rychen and colleagues' [WhaleSonic](../../SOURCES.md#s09-whalesonic). It averages receivers within events before averaging events and evenings. The selected exports cannot establish detector causality or caller identity.
