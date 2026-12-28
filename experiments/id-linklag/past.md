# Preceding anchors lose three reference links per date

[Plan](past-plan.md) · [Aggregate counts](past.csv) · [#3651 data and methods](../coda-sequence-links/README.md)

Among 366 ledger links, 330 are mandatory before the lag veto. Three nearest anchors retain all 330. Three strictly earlier anchors retain 321 (97.27%). Every loss occurs before three earlier anchors are available. No supported intact link fails the residual check and no unlisted link is mandatory.

| Date in #3651 order | Nearest | Earlier | Earlier retention | Targeted trials per direction | Forced substitutes per direction | Passing either rule |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 76 | 73 | 96.05% | 0 | 0 | 0 |
| 2 | 195 | 192 | 98.46% | 9 | 2 | 0 |
| 3 | 59 | 56 | 94.92% | 15 | 1 | 0 |

The third date misses the 95% requirement even with perfect retention after warm-up. The 24 targeted deletions in each direction cover 23 distinct A queries and 22 B queries. Each direction has three affected queries. Both rules have enough anchors to reject all three forced substitutes by their lag discrepancies. Opposite directions reuse links. These targeted deletions cannot certify arbitrary second losses.

The chain still uses later rows, and ledger construction itself uses timing. The two encounters therefore give a retrospective compatibility check only. In the CSV, short means inadequate history and reject means supported disagreement. Intact queries count distinct A rows. Reproduce from repository root with the pinned S01 dialogue file.

```sh
python3 -IB experiments/id-linklag/past.py sperm-whale-dialogues.csv > experiments/id-linklag/past.csv
```
