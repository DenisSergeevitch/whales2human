# Every legal split fits each of the 14 agreeing peers

In this [post hoc check](pflip-plan.md), peer timing alone cannot select the agreed gap partition once the peer is fixed. Each retained view admits one common lag for all clicks. That lag remains valid for any regrouping, including in the two annotation errors.

| Directed gap views | Number | Feasible / legal per view | Same proposed sizes only |
|---|---:|---:|---:|
| Agree, exact | 12 | 451/451 | 125/125 |
| Agree, wrong | 2 | 451/451 | 125/125 |
| Disagree, exact | 1 | 7/451 | 1/125 |

All 15 have alternatives when sizes are unknown. Only the discarded correct proposal becomes unique under the size constraint. For ten marks there are 512 assignments fixing the first mark, less 56 with a group under three and five disjoint splits. Equal groups give 126 assignments less one disjoint split.

Run `python -IB experiments/over-pulse/pflip.py /path/to/retagged.csv` with [S19A](../../SOURCES.md#s19a-retagged-deployment) from Assayag, Gero, Paradise and Diamant using Dominica Sperm Whale Project recordings. An optional second argument selects the pinned [peer.py](peer.py). [The script](pflip.py) prints aggregate histograms. It does not rerun peer selection for alternative partitions. Shared views and prior selection preclude independent validation of physical sources.
