# The opening gain shrinks with close competitors

[Diagnostic plan](droprival-plan.md) · [Results by loss and date](droprival.csv) · [S01 inputs](../coda-sequence-links/README.md)

Among the 33 original timing-rival queries per direction, losing the opening gave **6/33 correct with first observed marks and 18/33 with first matched marks** in each direction. The gain of 36.36 percentage points misses the 50-point requirement. Only the first date in direction A clears it.

| Date in parent order | Opening loss A, observed → matched | Opening loss B, observed → matched |
|---|---:|---:|
| 1 | 0 → 2 of 3 | 0 → 1 of 3 |
| 2 | 2 → 11 of 21 | 3 → 12 of 22 |
| 3 | 4 → 5 of 9 | 3 → 5 of 8 |

For deletions 2–5 the two rules give identical correct counts at each position. Across every single deletion, 17/33 A and 16/33 B queries remain correct using matched starts, versus 6/33 each with observed starts. No rival passed either combined test even after considering offers outside the original timing gate. Thus all other cases abstained and partner removal produced no substitutions.

CSV across rows count queries correct for all five losses and queries with each other outcome at least once. Directions can reuse calls, and all losses reuse the same catalogue. This selected timing challenge on two encounters cannot measure natural dropout or validate identity.

```sh
python3 -IB experiments/id-linklag/droprival.py sperm-whale-dialogues.csv > experiments/id-linklag/droprival.csv
```
