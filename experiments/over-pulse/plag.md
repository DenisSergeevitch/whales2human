# A common lag preserves every final agreement, including errors

[Plan](plag-plan.md) · [Code](plag.py) · [Date counts](plag.csv).
Exact / false calls among 670 held views. Arrows compare separate
group shifts with a single shift. Final selections were identical
view by view.

| Rule | Unique time match | Both issue | Agree on partition |
|---|---|---|---|
| Gap | 13/2 → 12/2 | 13/2 → 12/2 | 12/2 |
| Timing | 15/6 → 14/6 | 15/6 → 14/6 | 14/6 |
| Pulse | 8/16 → 7/16 | 4/8 → 4/8 | 4/0 |

On sw119 each rule lost one exact unique match. The admissible shifts
for the two groups were separated by 387 microseconds. No common match
remained. No other date lost a match, and no new unique matches
appeared. For gap and timing the stricter time test leaves no further
benefit from requiring identical partitions. For pulse that requirement
still removes six sequential and two mispartitioned overlapping views.

On sw091 and sw119 respectively gap retained 9 and 3 exact, plus one
wrong overlap on each date. Timing retained 9 and 5 exact with one
wrong overlap and two false single splits on each. Pulse retained two
exact on each. Neither remaining date contributed a final issue.
Agreement across recorders can reproduce an annotation error or repeat
the same proposed mistake. The reference cannot distinguish these.

Use the [parent inputs](peer-plan.md) from repository root.

```sh
python -IB experiments/over-pulse/plag.py S19A.csv
```
