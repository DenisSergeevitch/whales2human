# The two-millisecond gate misses the known double deployment

[Plan](tight-plan.md) · [Case provenance](provenance.md). Hits / eligible
13-click query groups, searching the whole target. All twelve reverse
counts were zero. Pace alone never gave a unique lead in these cells.

| Query → target | First half | Second half | Unique raw lead on full roster |
|---|---:|---:|---|
| 248a → 248b | 268/862 | 339/951 | both |
| 248b → 248a | 594/2291 | 0/1615 | first |
| 241a → 241b | 22/1476 | 19/2310 | neither |
| 241b → 241a | 25/1449 | 20/2206 | second |
| 241a → 243a | 1228/1476 | 1517/2310 | both |
| 243a → 241a | 1028/1037 | 1728/1728 | both |

Among 171 pairs only 241a/243a passed all four gates. Removing 243a
left 153 pairs and only 241a/b passed, despite distinct wearers.
Deleting the 248a/b edge in both directions changed neither result.
Thus the roster matters even with identical hits. A list's midpoint
does not guarantee simultaneous coverage. Zero hits cannot establish
separate wearers, and shared timing cannot establish one wearer.

Reproduce all 684 rows with the [pinned input](plan.md).

```sh
python -IB experiments/nor-control/search.py clall.txt 0.002
```

For each roster discard excluded rows first. Within query and half keep
a sole maximum of hits if it reaches ten times max(1, reverse). Intersect
the four retained directions and halves for each unordered pair.
