# Distinct isolated marks covered by clean histories

The regenerated flags reproduce all 12 clip counts and the six [published mixture totals](../weaker-arrivals/held-results.csv), including each method's restorations and interruptions separately. Of 749 eligible histories, 466 were clean under standard detection. Recent direction restored 18 and interrupted two. Level selection restored seven and interrupted none.

| Mixture | Eligible indices | Standard | Recent | Level |
|---|---:|---:|---:|---:|
| 1 | 156 | 71 | 80 | 78 |
| 2 | 239 | 221 | 219 | 221 |
| 3 | 117 | 47 | 49 | 48 |
| 4 | 170 | 31 | 50 | 37 |
| 5 | 142 | 89 | 92 | 92 |
| 6 | 301 | 285 | 285 | 285 |
| Total | 1,125 | 744 | 775 | 761 |

Recent covered 33 additional indices and lost two relative to standard. Coverage rose in four mixtures, fell in one and tied in one. Against level it rose in three, fell in one and tied in two. Mixture 4 alone contributed 13 of the 14 net extra indices over level.

Each index counts once per clip wherever any clean six-mark window includes it. Mixtures 3 and 5 gained coverage without increasing the [disjoint history count](pack.md). Overlapping histories can extend coverage by fewer than six marks. These indices measure coverage on the isolated lists. They do not establish new independent detections.

[Plan](check-plan.md) · [Code](check.py) · [Counts](check.txt) · [#3645 inputs](../weaker-arrivals/held-plan.md). Run `python3 -IB experiments/id-weakspan/check.py "$WINDOWS"`. Explicit index sets and merged intervals gave identical counts.
