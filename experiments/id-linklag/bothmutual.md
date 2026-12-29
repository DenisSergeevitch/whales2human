# Mutual uniqueness still accepts a substitute

[Plan](bothmutual-plan.md) · [Date and direction counts](bothmutual.txt) · [S01 panel and credits](../coda-sequence-links/README.md)

All changes occurred on 29 April 2014. Reciprocal uniqueness blocked the three wrong full-list decisions in direction B. Yet removing the designated B partner still left three substitute decisions on **one A query** under different losses. The zero-substitution requirement fails.

| Query and deletion positions | Trials | Correct, row → mutual | Wrong, row → mutual | Hidden substitutes, row → mutual | Correct throughout, row → mutual |
|---|---:|---:|---:|---:|---:|
| A different | 7,320 | 5,985 → 5,985 | 0 → 0 | 3 → 3 | 272 → 272 |
| B different | 7,320 | 5,988 → 5,985 | 3 → 0 | 3 → 0 | 273 → 272 |
| A same | 1,830 | 1,715 → 1,714 | 0 → 0 | 1 → 0 | 330 → 330 |
| B same | 1,830 | 1,715 → 1,714 | 0 → 0 | 1 → 0 | 331 → 330 |

Each direction has 366 queries. Repeated deletion scenarios and opposite directions share records. We count all eligible rows in both directions. Deleting the partner node removes it from the query's options but cannot change the reverse degree of another node on the partner side. The script verifies this shortcut against explicit node deletion for every unique remaining option. These constructed losses on two encounters cannot measure field error or identify emitters.

Run from repository root with the pinned S01 dialogue file.

```sh
python3 -IB experiments/id-linklag/bothmutual.py sperm-whale-dialogues.csv > experiments/id-linklag/bothmutual.txt
```
