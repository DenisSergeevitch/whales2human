# Fast call and going down, family by family (replay)

Page: [theories/current/meaning-units.md](../../theories/current/meaning-units.md) · [plan](plan.md), committed before the score.

Inputs, outside the repository, in a folder `D`: [S19A](../../SOURCES.md#s19a-retagged-deployment) `D/S19A/dswp-2014-2016-retagged-maor-2025.csv` and the [S06](../../SOURCES.md#s06-depth-and-posture) `prh` files in `D/S06`. `score.py` checks both against [inputs.sha256](../inputs.sha256) and prints whether they match. Depth is read through [tools/s06.py](../../tools/s06.py) with its default repair. Python 3 with NumPy and pandas.

```sh
python3 -I experiments/meaning-unit-descent/score.py --s19a D/S19A/dswp-2014-2016-retagged-maor-2025.csv --s06 D/S06 --sha experiments/inputs.sha256 --out experiments/meaning-unit-descent/results/score.txt
python3 -I experiments/meaning-unit-descent/recount.py --s19a D/S19A/dswp-2014-2016-retagged-maor-2025.csv --s06 D/S06 --out experiments/meaning-unit-descent/results/recount.txt
```

Expected: `score.txt` ends its primary block with `scored 4 of 4, passed 3, failed 1, wrong side 0 -> HELD ACROSS FAMILIES (exploratory)`; `recount.txt` ends with the same verdict. The bootstrap of the recount uses another seed, so its bounds differ in the second digit. Both take a few minutes. No manual step. `score.py --calls FILE` writes the 887 kept calls with depth and vertical speed (keep it outside the repository: S19A terms are unclear).
