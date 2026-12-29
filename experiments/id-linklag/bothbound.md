# How often does a match rely on different original indices?

When the two losses removed different positions, **5,990 of 7,320 trials** could match three marks without a clock gate or competitors. Of these, 5,988 had a match using identical original indices. The other two passed only through unequal indices, both from one listed pair on 29 April 2014. No four-mark alignment passed in this stratum.

| Loss positions | Marks | Compatible trials | Unequal indices only | Both kinds possible | Pairs passing every loss |
|---|---:|---:|---:|---:|---:|
| Different | 3 | 5,990 / 7,320 | 2 | 5 | 273 / 366 |
| Different | 4 | 0 / 7,320 | 0 | 0 | 0 / 366 |
| Equal | 3 | 1,716 / 1,830 | 0 | 1 | 331 / 366 |
| Equal | 4 | 1,423 / 1,830 | 0 | 0 | 273 / 366 |

Different deletions leave exactly three original positions in common. A four-mark pass would therefore require unequal indices. The direct subrange check on the five original time differences reproduced every same-index decision. The equal-loss four-mark count also matches the [single-loss ceiling](dropbound.md).

Reversing the query negates the offsets and preserves their range. Each row therefore applies to either direction. These are repeated artificial losses of the same pairs. A spacing match using unequal indices is accidental under the original-index convention. It does not show that a clock-gated retrieval accepted the alignment or chose the wrong partner.

[Plan](bothbound-plan.md) · [Code](bothbound.py) · [Date counts](bothbound.txt). Run `python3 -IB experiments/id-linklag/bothbound.py "$S01"` using the [parent inputs](../coda-sequence-links/README.md).
