# Five-list recount fails the bilateral requirement

The [independent search](ind-plan.md) found no forward match in the late half of 248b against 248a, despite 611 early matches. The known double deployment fails the required coverage. The only mutual winner in this subset, both before and after removing the 248 pairing, is the previously flagged 241a/243a overlap. A duplicate list can trigger the rule. These counts cannot establish a shared animal or independent observations.

| Query → target | Early hits / eligible | Reverse | Late hits / eligible | Reverse |
|---|---:|---:|---:|---:|
| 248a → 248b |271/862|1|348/951|6|
| 248b → 248a |611/2291|3|0/1615|1|
| 241a → 243a |1229/1476|3|1518/2310|4|
| 243a → 241a |1028/1037|3|1728/1728|4|
| 241a → 241b |23/1476|0|19/2310|0|
| 241b → 241a |27/1449|0|22/2206|0|

[Every ordered comparison](ind.csv) includes pace hits. For late 248b, mean pace matches 1582 groups against 248a and 1599 against 241a. Query halves use each list's own span and need not cover the same recording times. Rankings here are limited to five lists.

Run `python3 -IB experiments/nor-control/ind.py clall.txt` with NumPy and SciPy using [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) from Tiago A. Marques's supplement and the original tag teams. The [script](ind.py) verifies the digest, subtracts exact integer timestamps in units of 10⁻¹³ s, and searches the eligible 12-gap vectors by maximum distance. All eligible coordinates and distance differences are exactly representable in binary64.
