# Agreement improves precision but leaves few decisions

[Protocol](band-plan.md) · [Results](band.csv) · [Table and credit](plan.md)

On 464 queries the primary rule reproduces 67 correct and 47 wrong. The 2–14 kHz rule gives 67 correct and 42 wrong. Requiring the same unique pick saves 37 primary mistakes at the cost of 34 correct picks. Precision rises from 58.8% to 76.7%, but coverage falls from 24.6% to 9.3%.

Hiding the reference can turn a multiple match into a unique one. Repeating the search after removal gives 165, 149 and 100 substitutions respectively out of 464. Agreement alone gives 27/35 correct in the Atlantic and 6/8 in the Pacific, with 85/362 and 15/102 substitutions. Both miss all three performance targets despite 10 and 14 contributing weeks. Omitting both [#3556 recordings](../ipi-bandlimit/check.py) leaves 28/38 correct and 91/418 substitutions under agreement. The conclusion holds in both oceans.

Both bands share measurements, both directions reuse tracks and alternatives may represent the same animal. This tests retrieval of table tracks only. Replay with Python 3 and the full #3412 table.

```sh
python3 -IB experiments/ipi-rivals/band.py full-tracks.tsv > experiments/ipi-rivals/band.csv
```
